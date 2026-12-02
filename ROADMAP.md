# Roadmap

## M0 — bootstrap
- [x] Bounded generic BF VM and smoke tests.
- [x] Precisely documented fixed-input BF demonstration.
- [ ] Independent BF runner verification and benchmark baseline.

## M1 — lexer
- [ ] Define source buffer, token encoding, pointer invariants and error protocol.
- [ ] Tokenize decimal integers, identifiers, basic operators and newlines.
- [ ] Reject malformed and unsupported input.
Gate: distinct inputs produce correct token streams; no canned recognizers.

## M2 — expressions
- [ ] Decimal literals, unary signs, addition/subtraction, parentheses and precedence.
- [ ] Explicit integer limits and overflow behavior.
Gate: CPython differential tests across varied valid and invalid expressions.

## M3 — small usable subset
- [ ] Assignment, lookup, sequencing, print(expr).
Gate: nontrivial multi-line programs match CPython.

## M4 — control flow
- [ ] Comparisons, indentation, if/else, while.

## M5 — richer values
- [ ] Strings, lists, functions, call frames and memory management.

## Beyond reason
- [ ] Recursion, exceptions, imports, broader conformance.
- [ ] BFPyBench: compare direct BF editing against generated BF workflows.
- [ ] Self-host a coding agent (satire until feasible).

Record conformance cases, BF steps, peak tape index, BF source size, elapsed time, agent inference costs and human interventions per milestone.
