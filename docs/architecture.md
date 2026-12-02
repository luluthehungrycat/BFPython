# BFPython architecture — M1

## Implemented lexer pipeline

```text
ASCII Python-like source ─► developer-side EOT (0x04) input framing
                                      │
                                      ▼
                        src/lexer.bf (25,448 BF ops)
                           │ runtime classification
                           │ name/number state machine
                           │ ASCII single-op recognition
                           ▼
                  NUL-terminated binary token stream
                           │
             tools/lex.py: optional framing decoder / JSON view
```

**The BF artifact performs all token recognition.** No Python runtime code recognizes lexemes or delegates tokenization. The build-time Python generator merely emits BF instructions for the class tests and state machine. Parser/evaluator semantics remain unimplemented; when built they must run as BF too.

This lexer streams input: no source buffer is allocated. The BF runner provides each byte via `,`; source termination is explicitly framed by EOT (`0x04`) because the reference runtime maps physical EOF to zero, which must be rejected. The bundled CLI checks for in-band EOT. Tokens are emitted incrementally and not retained on the tape.

## Tape contract

The generated code accesses indices 0 through 23 inclusive:

| Cell | Ownership |
| --- | --- |
| 0 | Current input byte (`C`) |
| 1 | Outer-loop RUN flag |
| 2 | Token mode: 0 idle, 1 name, 2 decimal integer |
| 3 | Is ASCII name-start/continue character |
| 4 | Is ASCII digit |
| 5 | Is space or tab |
| 6 | Is physical LF |
| 7 | Is one-character punctuation |
| 8 | Current byte already handled |
| 9 | Name continuation (name character OR digit) |
| 10 | Mode selection scratch |
| 11 | Error flag (terminal) |
| 12 | Source terminator detection |
| 13–16 | Unused/reserved |
| 17 | Equality predicate temporary |
| 18–19 | Equality and copy/restore scratch |
| 20 | Temporary compare result |
| 21–22 | Predicate branch scratch |
| 23 | Literal-output byte scratch |

Generator macros track the pointer statically and always place control-flow tests at their own controlling flag. They consume temporary branch flags before executing nested actions, preventing nested branch tests from retaining a live branch flag. Copy macros restore source cells and clear their backup cell; scratch cells are reset before use.

All arithmetic on cells is modulo 256. No tape indexing by untrusted source data is performed. The generated program leaves the pointer at cell 0 at exit, assuming normally framed input and successful BF VM execution. The only required tape memory is 24 bytes, although the generic runner offers 30,000 cells by default.

## Error and invariants

Unrecognized bytes and missing EOT produce terminal `X\0` and stop scanning, with a pending name/number record closed first. Successfully framed input ends with `E\0`. No line or column positions are tracked yet. LF is physical, not a full Python logical-line token. Invalid Python *syntax* composed only of supported characters is intentionally out of scope; see SPEC.md.

All source is compiled to conventional BF characters only; no custom VM opcodes are used. Build-time source is checked for bit-for-bit reproducibility by CI.

## Future parser/evaluator

The long-term pipeline will be BF lexer -> BF parser -> BF evaluator, with a BF-managed symbol table, value representation and stacks. It is not acceptable to smuggle an AST evaluator into `tools/lex.py`, the reference VM or the code generator.
