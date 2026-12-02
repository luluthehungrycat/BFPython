# BFPython 🧠💀

**A Python interpreter written in Brainfuck.** Python, without the luxury of being written in C.

> An experiment in artificial intelligence and artificial stupidity.

## Status

M0: bootstrap only. The BF program recognizes the ASCII prefix `print(1)\n` and emits `1\n`. This is a fixed-input demonstration, NOT a general parser or Python interpreter. Trailing input is currently ignored.

## Quick start

Python 3 is needed only for development tooling, not target-language semantics.

```sh
python3 tools/bfrun.py src/bfpython.bf --input 'print(1)\n'
python3 -m unittest discover -s tests -v
```

## Layout

- src/ — production Brainfuck
- tools/ — bounded generic BF runner and future build-time macros
- tests/ — regression and future CPython differential tests
- examples/ — target Python programs
- docs/ — architecture and tape conventions
- AGENTS.md — agent rules (CLAUDE.md is a symlink)
- SPEC.md — execution contract
- ROADMAP.md — milestone acceptance gates

The interpreter must implement Python semantics entirely in ordinary Brainfuck. Host-language tools may generate BF reproducibly, but must never evaluate target Python on its behalf.

Full CPython compatibility is a long-term aspiration, not a release promise. Track conformance, BF steps, tape use, agent costs and human interventions.

License: see LICENSE.
