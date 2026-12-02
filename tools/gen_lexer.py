#!/usr/bin/env python3
"""Deterministic build-time generation of a streaming Brainfuck lexer.

This generator constructs BF source only. All classification and tokenization
occur at runtime inside the emitted BF, not in this Python process.
"""
from pathlib import Path


class BF:
    def __init__(self):
        self.parts = []
        self.pos = 0

    def emit(self, s):
        assert all(c in '><+-.,[]' for c in s)
        self.parts.append(s)

    def at(self, n):
        if n > self.pos:
            self.emit('>' * (n - self.pos))
        else:
            self.emit('<' * (self.pos - n))
        self.pos = n

    def clear(self, i):
        self.at(i)
        self.emit('[-]')

    def inc(self, i, v=1):
        self.at(i)
        self.emit('+' * (v % 256))

    def dec(self, i, v=1):
        self.at(i)
        self.emit('-' * (v % 256))

    def set(self, i, v):
        self.clear(i)
        self.inc(i, v)

    def copy(self, src, dest, backup=19):
        """Add src to dest preserving src; backup must be zero and distinct."""
        assert len({src, dest, backup}) == 3
        self.at(src)
        self.emit('[')
        self.dec(src)
        self.inc(dest)
        self.inc(backup)
        self.at(src)
        self.emit(']')
        self.at(backup)
        self.emit('[')
        self.dec(backup)
        self.inc(src)
        self.at(backup)
        self.emit(']')

    def branch(self, flag, action):
        """Run action once iff flag nonzero, consume flag."""
        self.at(flag)
        self.emit('[')
        self.clear(flag)
        action()
        self.at(flag)
        self.emit(']')

    def eq(self, src, expected, flag):
        """Set flag to 1 if src equals constant, 0 otherwise.

        18 and 19 are temporary copy/restore scratch, 20 is test boolean.
        """
        assert flag not in (18, 19, 20) and src not in (18, 19, 20)
        self.clear(18)
        self.copy(src, 18)
        self.dec(18, expected)
        self.set(20, 1)
        self.branch(18, lambda: self.clear(20))
        self.clear(flag)
        self.copy(20, flag)
        self.clear(20)

    def match_into(self, src, expected, target):
        self.eq(src, expected, 17)
        self.branch(17, lambda: self.set(target, 1))

    def nz(self, src, action):
        """Non-destructive test; scratch 21/19."""
        assert src not in (19, 21)
        self.clear(21)
        self.copy(src, 21)
        self.branch(21, action)

    def zero(self, src, action):
        assert src not in (19, 21, 22)
        self.clear(21)
        self.copy(src, 21)
        self.set(22, 1)
        self.branch(21, lambda: self.clear(22))
        self.branch(22, action)

    def outconst(self, n):
        self.set(23, n)
        self.at(23)
        self.emit('.')

    def outc(self):
        self.at(0)
        self.emit('.')


def build():
    b = BF()
    # Cell map:
    # 0 current byte; 1 run; 2 mode: 0 idle 1 name 2 integer
    # 3 name flag 4 digit 5 whitespace 6 LF 7 punctuation
    # 8 handled 9 continuation 10 selector 11 error
    # 12 terminal 13 helper; 17 equality; 18/19 copy temps
    # 20 comparison result; 21/22 branch temps; 23 print temp
    # Input protocol: program bytes + ASCII EOT (0x04).
    # BF VM's EOF=0 is distinguishable and explicitly rejected.

    def close_token():
        b.nz(2, lambda: b.outconst(0))
        b.clear(2)

    def terminate():
        close_token()
        b.outconst(ord('E'))
        b.outconst(0)
        b.clear(1)

    def reject():
        b.outconst(ord('X'))
        b.outconst(0)
        b.set(11, 1)
        b.clear(1)

    def classify():
        for r in (3, 4, 5, 6, 7):
            b.clear(r)
        for k in list(range(65,91)) + list(range(97,123)) + [95]:
            b.match_into(0,k,3)
        for k in range(48,58):
            b.match_into(0,k,4)
        for k in (32,9):
            b.match_into(0,k,5)
        b.match_into(0,10,6)
        for k in map(ord, '=+-()'):
            b.match_into(0,k,7)

    def process():
        classify()
        b.clear(8)
        # For NAME, name or decimal digit continues the current token.
        def name_mode():
            b.clear(9)
            b.copy(3,9)
            b.copy(4,9)
            def keep():
                b.outc()
                b.set(8,1)
            b.nz(9, keep)
            b.zero(8,close_token)
        b.eq(2,1,10)
        b.branch(10,name_mode)
        # For INTEGER, only decimal digits can continue.
        def int_mode():
            def keep():
                b.outc()
                b.set(8,1)
            b.nz(4,keep)
            b.zero(8,close_token)
        b.eq(2,2,10)
        b.branch(10,int_mode)
        # If character wasn't consumed by active token, start another.
        def dispatch():
            def start_name():
                b.outconst(ord('N'))
                b.outc()
                b.set(2,1)
                b.set(8,1)
            b.nz(3,start_name)
            def start_int():
                b.outconst(ord('I'))
                b.outc()
                b.set(2,2)
                b.set(8,1)
            b.zero(8,lambda: b.nz(4,start_int))
            def skip():
                b.set(8,1)
            b.zero(8, lambda: b.nz(5,skip))
            def newline():
                b.outconst(ord('L'))
                b.outconst(0)
                b.set(8,1)
            b.zero(8, lambda: b.nz(6,newline))
            def punct():
                b.outconst(ord('P'))
                b.outc()
                b.outconst(0)
                b.set(8,1)
            b.zero(8, lambda: b.nz(7,punct))
            b.zero(8, reject)
        b.zero(8, dispatch)

    b.set(1,1)
    b.at(0)
    b.emit(',')
    b.at(1)
    b.emit('[')
    b.eq(0,4,12)
    b.branch(12, terminate)
    def work():
        process()
        b.nz(1, lambda: (b.at(0),b.emit(',')))
    b.nz(1,work)
    b.at(1)
    b.emit(']')
    b.at(0)
    return ''.join(b.parts)


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true', help='fail if artifact is stale')
    p.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'src' / 'lexer.bf')
    args = p.parse_args()
    code = build() + '\n'
    if args.check:
        if not args.output.is_file() or args.output.read_text() != code:
            p.error(f'{args.output} does not match generator output')
    else:
        args.output.write_text(code, encoding='ascii')
    print(f'{len(code.strip())} BF instructions', flush=True)


if __name__ == '__main__':
    main()
