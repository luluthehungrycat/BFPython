#!/usr/bin/env python3
"""Bounded development-time BF VM; not a Python-language interpreter."""
import argparse
import codecs
import sys
from pathlib import Path


class BFError(Exception):
    pass


def run(program: str, data: bytes = b'', *, steps: int = 1_000_000,
        tape_size: int = 30_000) -> tuple[bytes, int, int]:
    """Return stdout, command steps, maximum visited pointer index."""
    if steps < 1 or tape_size < 1:
        raise ValueError('steps and tape_size must be positive')
    code = ''.join(c for c in program if c in '><+-.,[]')
    stack = []
    jumps = {}
    for i, op in enumerate(code):
        if op == '[':
            stack.append(i)
        elif op == ']':
            if not stack:
                raise BFError('unmatched closing bracket')
            j = stack.pop()
            jumps[i] = j
            jumps[j] = i
    if stack:
        raise BFError('unmatched opening bracket')
    tape = bytearray(tape_size)
    ptr = pc = read = count = peak = 0
    out = bytearray()
    while pc < len(code):
        if count >= steps:
            raise BFError('execution step budget exhausted')
        op = code[pc]
        count += 1
        if op == '>':
            ptr += 1
            if ptr >= tape_size:
                raise BFError('tape right bound exceeded')
            peak = max(peak, ptr)
        elif op == '<':
            if ptr == 0:
                raise BFError('tape left bound exceeded')
            ptr -= 1
        elif op == '+':
            tape[ptr] = (tape[ptr] + 1) & 255
        elif op == '-':
            tape[ptr] = (tape[ptr] - 1) & 255
        elif op == ',':
            tape[ptr] = data[read] if read < len(data) else 0
            read += read < len(data)
        elif op == '.':
            out.append(tape[ptr])
        elif op == '[' and not tape[ptr]:
            pc = jumps[pc]
        elif op == ']' and tape[ptr]:
            pc = jumps[pc]
        pc += 1
    return bytes(out), count, peak


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source', type=Path)
    ap.add_argument('--input', default='', help=r'ASCII input with \n escapes')
    ap.add_argument('--max-steps', type=int, default=1_000_000)
    ap.add_argument('--tape-size', type=int, default=30_000)
    args = ap.parse_args()
    try:
        payload = codecs.decode(args.input, 'unicode_escape').encode('ascii')
        out, count, peak = run(args.source.read_text(encoding='ascii'), payload,
                               steps=args.max_steps, tape_size=args.tape_size)
    except (BFError, ValueError, UnicodeError, OSError) as exc:
        ap.exit(1, f'bfrun: {exc}\n')
    sys.stdout.buffer.write(out)
    print(f'[BF VM: {count} steps; peak tape index {peak}]', file=sys.stderr)


if __name__ == '__main__':
    main()
