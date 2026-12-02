# BFPython 🧠💀

**A Python interpreter written in Brainfuck.** Python, without the luxury of being written in C.

> An experiment in artificial intelligence and artificial stupidity.

## Status: M1, streaming lexer

We now have a **real streaming lexer implemented in ordinary Brainfuck**, generated reproducibly from `tools/gen_lexer.py`. It recognizes varying ASCII identifiers, decimal digit runs, spaces/tabs, physical LF and the single-character operators `= + - ( )`. Unsupported bytes cause an explicit error record. It does **not** parse or execute Python yet.

The original M0 artifact (`src/bfpython.bf`) still demonstrates a fixed-input `print(1)\n` recognizer. **Do not mistake it for a Python interpreter.** M1 is a distinct, genuinely data-dependent lexer (`src/lexer.bf`).

## Try it

Requires Python 3 for development tooling and a generic Brainfuck VM; the target-language tokenization itself executes **only inside the generated BF**.

```sh
python3 tools/gen_lexer.py --check
python3 tools/lex.py examples/hello.py
printf 'answer = 42\nprint(answer + 7)\n' | python3 tools/lex.py -
python3 -m unittest discover -s tests -v
```

The lexer CLI displays JSON records named `N` (identifier), `I` (decimal digit run), `P` (punctuation), `L` (physical newline), `E` (end), `X` (error); see [SPEC.md](SPEC.md) for precise framing. JSON decoding and input framing are **transport utilities**, not host-side Python lexical analysis.

For direct use with any standard byte-oriented BF implementation, run `src/lexer.bf` with your source bytes **followed by byte `0x04` (EOT)**. Inspect the raw NUL-delimited token stream on stdout. The bounded reference VM uses 8-bit wrapping cells, 30,000 tape cells by default, EOF=0 and no host callbacks. The CLI uses a tighter 256-cell tape and an 80-million-step execution budget.

## Project layout

- `src/` — production Brainfuck (`lexer.bf` is M1; `bfpython.bf` remains M0).
- `tools/gen_lexer.py` — deterministic build-time BF generator; no runtime Python evaluation.
- `tools/bfrun.py` — bounded generic Brainfuck VM for development/tests.
- `tools/lex.py` — byte framing and token-record display; **not** the lexer itself.
- `tests/` — BF execution, negative tests, CPython `tokenize` differential tests and seeded random cases.
- `examples/` — future Python programs.
- `docs/` — architecture and tape ownership.
- `AGENTS.md` — agent rules; `CLAUDE.md` symlinks to it.
- `SPEC.md`, `ROADMAP.md` — explicit constraints and milestones.

## Scope and performance

This is deliberately **not** full Python tokenization. In particular there are no strings, comments, indentation, logical-line joining, Unicode, multi-character operators, number grammar or syntax errors yet. The lexer reports *physical* newlines. Tests compare against CPython only for the documented common subset; see the limitations in SPEC.md.

The generated lexer uses 25,448 BF instructions and visits tape cell indices 0–23. On the bounded Python reference VM, `print(1)\n` takes approximately **4,443,334 BF steps**. This is an instruction-count report, not a wall-clock benchmark; optimization is explicitly future work.

The actual interpreter must eventually implement Python semantics entirely in ordinary BF. Build-time macros are allowed, but must emit plain BF; host languages may serve as independent test oracles. Full CPython compatibility is an aspiration, not a promise.

License: see `LICENSE`.
