# Roadmap

## M0 — bootstrap
- [x] Bounded generic BF VM and smoke tests.
- [x] Precisely documented fixed-input BF demonstration.
- [x] BF instruction-count and peak-tape baseline (M1 adds a measured reference case).
- [ ] Independent BF runtime cross-check beyond the bundled reference VM.

## M1 — streaming lexer (Issue #2)
- [x] Define explicit input framing, token encoding, pointer invariants and error protocol.
- [x] Tokenize variable ASCII name and decimal-digit runs, basic operators, spaces/tabs and physical LF in *actual BF*.
- [x] Reject unrecognized bytes and malformed input framing with terminal error records.
- [x] Differential tests against CPython's `tokenize` **within the documented common subset**, plus seeded randomized and negative tests.
- [x] Reproducible generator, bounded runtime, source size and instruction-count report.

Scope note: a streaming architecture deliberately does not buffer source. Tokenization is not yet a Python parser or full Python lexical grammar. Compound operators, logical lines, indentation, numeric grammar, Unicode and precise error diagnostics remain future work.

## M1.1 — lexer robustness/performance (follow-up)
- [ ] Reduce ~4.4 million BF steps required for `print(1)\n`.
- [ ] Add position/line tracking and error byte offsets.
- [ ] Reject/recognize multi-character tokens and implement full numeric lexical grammar.
- [ ] Document BF runtime interoperability with an independently implemented runner.

## M2 — expressions
- [ ] Decimal literals, unary signs, addition/subtraction, parentheses and precedence.
- [ ] Explicit integer limits and overflow behavior.
Gate: CPython differential tests across varied valid and invalid expressions.

## M3 — small usable subset
- [ ] Assignment, lookup, sequencing, `print(expr)`.
Gate: nontrivial multi-line programs match CPython.

## M4 — control flow
- [ ] Comparisons, indentation, if/else, while.

## M5 — richer values
- [ ] Strings, lists, functions, call frames and memory management.

## Beyond reason
- [ ] Recursion, exceptions, imports, broader conformance.
- [ ] BFPyBench: compare direct BF editing against generated BF workflows.
- [ ] Self-host a coding agent (satire until feasible).

Track conformance cases, BF steps, peak tape index, BF source size, elapsed time, agent inference costs and human interventions for each milestone.
