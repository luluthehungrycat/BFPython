# Architecture (proposed, not implemented)

ASCII source -> BF input buffer -> BF lexer -> BF parser -> BF evaluator -> stdout/errors.

All semantic stages must execute in Brainfuck. The host VM provides only generic tape operations and byte I/O.

Proposed tape regions: input, tokens, scratch arithmetic, evaluation stack, symbols, output. Specify cell ownership, bounds and pointer conventions before implementation. Multi-byte indexes and integers require explicit carry/borrow.

Build-time named macros and deterministic code generation are allowed; generated output must be plain BF, with auditable source maps or annotations. Test against an independent BF runner.

M0 has no lexer or parser: cell 0 is a success flag and cell 1 is input comparison scratch. Next step is a real input buffer, not more canned recognizers.
