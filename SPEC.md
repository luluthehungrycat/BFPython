# BFPython specification — bootstrap draft

## Goal

Interpret a documented Python 3 subset entirely in standard Brainfuck. The host provides only generic BF execution. Python reference: https://docs.python.org/3/reference/lexical_analysis.html and https://docs.python.org/3/reference/simple_stmts.html .

## BF execution contract

- Eight commands: ><+-.,[]; all other source characters ignored.
- 30,000 initially zeroed unsigned 8-bit cells; pointer initially zero.
- Arithmetic wraps modulo 256; pointer out of bounds is an error.
- Input and output are raw bytes; EOF sets current cell to zero.
- Unmatched brackets are rejected before execution.
- Configurable instruction budget; exhaustion is an error.
- ASCII target source initially; Unicode unsupported.

## M0 implemented

The BF artifact recognizes the nine-byte prefix print(1) followed by LF and outputs 1 followed by LF. It ignores trailing input and emits nothing on a prefix mismatch. This is a demonstration only, with no general error signaling or parsing.

## Planned subset

M1: ASCII tokens for decimal integers, names, whitespace, LF, =, +, -, parentheses. Define token format, bounds and error protocol.
M2: bounded integer expressions with precedence and parentheses. Define signedness and overflow before implementation.
M3: assignments, identifier lookup, statement sequencing, print(expr).
M4+: control flow, strings, lists, functions, broader Python semantics.

Each declared supported feature must match CPython observable output and relevant error classification within documented restrictions. Reject unsupported input explicitly after M0. Do not promise exact tracebacks or unrestricted Python semantics.

All test executions must be step- and tape-limited. Host-side Python evaluation is permitted only as an independent test oracle, never as the implementation.
