# BFPython specification — M1 lexer

## Goal and references

Interpret a documented Python 3 subset entirely in standard Brainfuck. The host only provides generic BF tape and byte I/O. Reference for lexical behavior: [Python lexical analysis](https://docs.python.org/3/reference/lexical_analysis.html) and [the `tokenize` module](https://docs.python.org/3/library/tokenize.html).

## BF execution contract

- Eight BF commands: `><+-.,[]`; all other source characters ignored.
- Up to 30,000 initially zeroed unsigned 8-bit cells in the reference runtime; pointer begins at zero, arithmetic wraps modulo 256, out-of-bounds pointer is an error.
- Input/output are raw bytes, EOF loads zero, brackets are validated before execution and steps are bounded.
- M1 generated BF only uses cells 0–23 (24 cells); the CLI configures a 256-cell tape.
- No special built-ins, host callbacks, host Python parser, dynamic compilation, or evaluation of Python target programs.

## Implemented M0 (unchanged)

`src/bfpython.bf` recognizes exactly the initial ASCII bytes `print(1)\n` and outputs `1\n`. It does not interpret general Python; trailing input is ignored.

## Implemented M1 — actual streaming BF lexer

`src/lexer.bf` consumes ASCII input byte by byte and emits token records as it reads. Source is **not buffered** in the lexer; this avoids early buffer-size and address constraints. The host-side wrapper appends a reserved `0x04` (EOT) byte to explicitly signal source termination; it rejects in-band `0x04`. A raw BF runtime reading malformed input without EOT will receive EOF=0 and emit an error token. Input NUL (`0x00`) is an unsupported byte, **not** an EOF marker at the protocol level.

The current input is a byte sequence `source || 0x04`; the last marker is transport framing rather than Python source. A raw BF caller must avoid in-band EOT; the bundled CLI enforces that constraint. The wrapper limits source size to 4096 bytes; the default instruction budget normally caps practical length much earlier.

### Token stream (binary, not JSON)

Each record is `K || payload || 0x00`, where `K` is one ASCII kind byte:

| Kind | Meaning | Payload |
| --- | --- | --- |
| `N` | ASCII identifier or keyword lexeme | `[A-Za-z_][A-Za-z0-9_]*` |
| `I` | Decimal digit run (not validated numeric literal) | `[0-9]+` |
| `P` | One supported operator/delimiter | One byte in `= + - ( )` |
| `L` | One physical `LF` byte | Empty |
| `E` | Correctly framed end of source | Empty, terminal record |
| `X` | Unsupported byte or missing EOT | Empty, terminal **error** record |

Spaces and tabs between tokens are discarded. The byte `0x00` is reserved for record boundaries; lexeme contents cannot contain it. For unsupported input, a pending `N` or `I` record is closed, then a terminal `X\0` record is emitted. No `E\0` follows an error. This first implementation does not encode the offending byte or position; debug/error locations are future work.

**Example:** source `x=12\n` with appended EOT yields `Nx\0P=\0I12\0L\0E\0` (written with `\0` escapes for clarity).

`tools/lex.py` transforms these **already classified** BF records to displayable JSON; it does not tokenize source or evaluate Python. Parser/evaluator stages must also be implemented in BF.

### Scope limitations

- ASCII identifiers (`A-Z`, `a-z`, `_`) and ASCII digits only; non-ASCII bytes are rejected. Keywords are emitted as `N` and remain unvalidated.
- A run of decimal digits is an `I` lexeme, even if CPython would split invalid decimal notation such as `0123`; numeric grammar is a subsequent milestone.
- `12abc` becomes `I12` followed by `Nabc`; syntax validation is not implemented.
- The five single-character punctuation tokens are emitted independently: `==` becomes two `P=` records, **not** a Python `==` token. No compound operators, floats, base-prefixed integers, strings or comments.
- Each `LF` produces `L`, including empty lines and lines inside parentheses. No `INDENT`/`DEDENT`, logical `NEWLINE` versus `NL`, continuation handling or parenthesis checking; leading indentation is currently ignored.
- `CR` and `CRLF` are unsupported. NUL, quoted strings, `#`, `:` and other unrecognized input fail with `X`.
- A transport EOT in source is rejected by the CLI but cannot be distinguished from the ending marker by a raw unvalidated BF caller.

CPython-differential tests therefore cover only inputs whose tokenization is common to the supported subset, with physical LF mapped to Python's `NEWLINE` / `NL`. The tests do **not** claim general Python compatibility.

## Planned next milestones

M2: bounded integer expressions with precedence and parentheses; define signedness and overflow first. M3: assignments, identifier lookup, statement sequencing and `print(expr)`. M4+: control flow, strings, lists, functions and more syntax.

All tests must be step- and tape-limited, and all actual target-language semantics must execute inside BF. CPython is permitted **only** as an independent test oracle.
