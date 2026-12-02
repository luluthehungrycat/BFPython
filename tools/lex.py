#!/usr/bin/env python3
"""Run the genuine BF lexer and decode its output framing (not Python syntax)."""
import argparse
import json
from pathlib import Path
import sys

from bfrun import BFError, run

ROOT = Path(__file__).resolve().parents[1]
VALID = frozenset('NIPLEX')


def frame_source(source: bytes) -> bytes:
    """Append reserved EOT terminator; reject in-band terminators."""
    if b'\x04' in source:
        raise ValueError('input contains reserved EOT (0x04) delimiter')
    return source + b'\x04'


def decode(output: bytes) -> list[tuple[str, bytes]]:
    """Decode BF output, without deciding whether tokens are legal Python."""
    result = []
    pos = 0
    while pos < len(output):
        kind = chr(output[pos])
        if kind not in VALID:
            raise ValueError(f'unknown token kind at offset {pos}: {output[pos]}')
        end = output.find(b'\x00', pos+1)
        if end == -1:
            raise ValueError('truncated token record')
        payload = output[pos+1:end]
        if ((kind in 'NI' and not payload) or
                (kind == 'P' and len(payload) != 1) or
                (kind == 'X' and payload) or
                (kind in 'LE' and payload)):
            raise ValueError(f'invalid {kind} token payload')
        result.append((kind, payload))
        pos = end+1
        if kind in 'EX':
            if pos != len(output):
                raise ValueError('unexpected tokens after end/error')
            return result
    raise ValueError('missing end/error token')


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', nargs='?', default='-', help='ASCII source file, or - for stdin')
    p.add_argument('--max-steps', type=int, default=80_000_000)
    p.add_argument('--tape-size', type=int, default=256)
    args = p.parse_args()
    try:
        data = (sys.stdin.buffer.read(4097) if args.source == '-'
                else Path(args.source).read_bytes())
        if len(data) > 4096:
            raise ValueError('source larger than 4096-byte safety limit')
        raw, steps, peak = run(
            (ROOT / 'src/lexer.bf').read_text(encoding='ascii'),
            frame_source(data), steps=args.max_steps, tape_size=args.tape_size,
        )
        tokens = decode(raw)
        print(json.dumps([
            {'kind': kind, 'text': value.decode('ascii', errors='backslashreplace')}
            for kind, value in tokens
        ], indent=2))
        print(f'[BF: {steps} steps, peak tape index {peak}]', file=sys.stderr)
        return 2 if tokens[-1][0] == 'X' else 0
    except (ValueError, BFError, OSError) as exc:
        print(f'lex: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
