"""BF lexer behavior and differential tests against CPython tokenize."""
import importlib.util
import io
from pathlib import Path
import random
import token
import tokenize
import unittest

ROOT = Path(__file__).resolve().parents[1]


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bfrun = module('bfrun', 'tools/bfrun.py')
# tools/lex.py imports bfrun, which also needs to be in sys.modules.
import sys
sys.modules['bfrun'] = bfrun
lex = module('lex_cli', 'tools/lex.py')
generator = module('gen_lexer', 'tools/gen_lexer.py')
CODE = (ROOT / 'src/lexer.bf').read_text(encoding='ascii')


def actual(source: bytes, *, budget=80_000_000):
    raw, steps, peak = bfrun.run(CODE, lex.frame_source(source), steps=budget,
                                 tape_size=256)
    return lex.decode(raw), steps, peak


def oracle(source: bytes):
    """Comparison limited to subset of CPython tokenize (no indentation etc)."""
    tokens = []
    for t in tokenize.tokenize(io.BytesIO(source).readline):
        if t.type == tokenize.ENCODING:
            continue
        if t.type == tokenize.ENDMARKER:
            tokens.append(('E', b''))
        elif t.type == tokenize.NAME:
            tokens.append(('N', t.string.encode('ascii')))
        elif t.type == tokenize.NUMBER:
            tokens.append(('I', t.string.encode('ascii')))
        elif t.type == tokenize.OP:
            tokens.append(('P', t.string.encode('ascii')))
        elif t.type in (tokenize.NL, tokenize.NEWLINE):
            tokens.append(('L', b''))
        else:
            raise AssertionError(f'out-of-subset CPython token: {token.tok_name[t.type]}')
    return tokens


class GenerationTests(unittest.TestCase):
    def test_artifact_exactly_reproducible(self):
        self.assertEqual(generator.build() + '\n', CODE)

    def test_lexer_is_pure_bf(self):
        self.assertEqual(set(CODE.strip()) - set('><+-.,[]'), set())


class LexerTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(actual(b'')[0], [('E', b'')])

    def test_name_and_number_grouping(self):
        self.assertEqual(actual(b'_name42 Aa8 0012\n')[0], [
            ('N', b'_name42'), ('N', b'Aa8'), ('I', b'0012'),
            ('L', b''), ('E', b'')])

    def test_physical_newline_and_spaces(self):
        self.assertEqual(actual(b'\n  \t\n')[0], [
            ('L', b''), ('L', b''), ('E', b'')])

    def test_eot_is_not_eof(self):
        self.assertEqual(lex.decode(bfrun.run(CODE, b'foo', steps=10_000_000,
                                             tape_size=256)[0]),
                         [('N', b'foo'), ('X', b'')])

    def test_reject_unsupported_byte(self):
        for source, prefix in [
            (b'foo@more', [('N', b'foo')]),
            (b'\xff', []),
            (b'\x00', []),
            (b'"str"', []),
            (b'a\r\nb', [('N', b'a')]),
            (b'\x0b', []),
        ]:
            with self.subTest(source=source):
                tokens, _, _ = actual(source)
                self.assertEqual(tokens[:-1], prefix)
                self.assertEqual(tokens[-1][0], 'X')

    def test_inband_eot_is_forbidden(self):
        with self.assertRaises(ValueError):
            lex.frame_source(b'a\x04b')

    def test_step_and_tape_budgets(self):
        with self.assertRaises(bfrun.BFError):
            actual(b'print(1)\n', budget=200)
        with self.assertRaises(bfrun.BFError):
            bfrun.run(CODE, b'a\x04', steps=80_000_000, tape_size=16)

    def test_decoder_rejects_bad_frames(self):
        for bad in (b'', b'F\x00', b'N\x00E\x00', b'Eextra\x00',
                    b'X!\x00', b'E\x00E\x00', b'P==\x00'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                lex.decode(bad)

    def test_differential_cpython_examples(self):
        for source in [
            b'print(1)\n', b'answer = 42\nprint(answer + 7)\n',
            b'X2 + y_5 - 000\n', b'a = ( 6 + 8 )\n',
            b'foo\t=\t123\n', b'First_1 + SECOND2\n',
        ]:
            with self.subTest(source=source):
                got, _, _ = actual(source)
                self.assertEqual(got, oracle(source))

    def test_differential_randomized_tokens(self):
        rng = random.Random(20261202)
        names = ('a', '_A8', 'foo', 'AbC9', 'print', 'Q')
        ops = ('+', '-', '=')
        for _ in range(12):
            source = (' '.join(rng.choice((rng.choice(names),
                                             str(rng.randrange(10000)),
                                             rng.choice(ops)))
                               for _ in range(rng.randrange(2, 8))) + '\n').encode('ascii')
            with self.subTest(source=source):
                got, _, _ = actual(source)
                self.assertEqual(got, oracle(source))

    def test_benchmark_smoke(self):
        result, steps, peak = actual(b'answer = 42\n')
        self.assertEqual(result[-1], ('E', b''))
        self.assertLess(steps, 80_000_000)
        self.assertLess(peak, 256)


if __name__ == '__main__':
    unittest.main()
