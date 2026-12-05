# Coherent processing benchmark

Eight small deterministic cases cover QRDA, FRQA, three QRDS operations
(eligible fractional toggle, blocked fractional toggle, word transposition),
QRMA-inspired, NEQR and FRQI. Each edit is appended to the prepared circuit.
An independently specified expected classical output is encoded solely as
the validation reference, never by the editing API. The unit tests additionally
check entire computational-basis permutations and actual QRDS shot recovery.

For each case, compare full complex-state fidelity with the target and with
the original after inverse; also report input-to-output fidelity. Report raw
and transpiled size/depth and CX counts of preparation, standalone operation
and combined circuit, and the difference combined minus preparation. The
standalone operation and compiler-dependent combined delta are not identical.
The latter can be negative after optimization.

Common all-to-all basis rz/sx/x/cx, optimization 1, transpiler seed 42;
no routing, noise, hardware or quantum-advantage claims. Cases are functional
examples, not matched statistical comparisons of all representations. The
blocked QRDS toggle still consumes gates even though it preserves the sample.
Do not count blocked writes as useful payload.

Run:

```bash
python examples/processing/generate_processing_report.py --output-dir processing-evidence
```

The report and operation-only logical circuits are generated from the actual
tested commit. Security, capacity, extraction, robustness and detection
require a distinct Phase 4 evaluation.
