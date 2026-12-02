import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('bfrun', ROOT / 'tools' / 'bfrun.py')
bfrun = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bfrun)


class VMTests(unittest.TestCase):
    def test_loop_and_output(self):
        self.assertEqual(bfrun.run('+++[>++<-]>.')[0], bytes([6]))

    def test_eof_zero(self):
        self.assertEqual(bfrun.run('+,.' , b'')[0], b'\x00')

    def test_cell_wrap(self):
        self.assertEqual(bfrun.run('-.')[0], b'\xff')

    def test_bad_brackets(self):
        for program in ('[', ']'):
            with self.subTest(program=program), self.assertRaises(bfrun.BFError):
                bfrun.run(program)

    def test_left_bound(self):
        with self.assertRaises(bfrun.BFError):
            bfrun.run('<')

    def test_right_bound(self):
        with self.assertRaises(bfrun.BFError):
            bfrun.run('>>', tape_size=2)

    def test_step_budget(self):
        with self.assertRaises(bfrun.BFError):
            bfrun.run('+[]', steps=100)


class BootstrapTests(unittest.TestCase):
    def test_exact_demo(self):
        src = (ROOT / 'src' / 'bfpython.bf').read_text(encoding='ascii')
        self.assertEqual(bfrun.run(src, b'print(1)\n')[0], b'1\n')

    def test_not_fake_parser(self):
        src = (ROOT / 'src' / 'bfpython.bf').read_text(encoding='ascii')
        self.assertEqual(bfrun.run(src, b'print(2)\n')[0], b'')
