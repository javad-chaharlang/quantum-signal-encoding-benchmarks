# Task-driven cross-modal representation selection

This is a qualitative, task-driven matrix, not an experimental superiority ranking.
The v0.5.0 matched comparison and v0.6.0 coherent-processing benchmark give
small-case resource/readout and operation evidence. Security-specific tests
belong to later phases.

| Method | Information | Local operation on prepared state | Readout limitation | Candidate use |
|---|---|---|---|---|
| QRDA | unsigned amplitude words; offset | controlled word XOR validated | address coverage | unsigned audio comparator |
| FRQA | signed integer words | controlled word XOR validated | address coverage | signed audio comparator |
| QRDS | signed fixed-point words | guarded fractional toggle and word swap validated | coverage and invalid code handling | fractional audio embedding experiments |
| QRMA-inspired | signed words, channel/time | controlled XOR validated | joint address coverage and preparation | multichannel tasks only |
| FRQI | one color qubit, angle | controlled RY validated | coverage and conditional estimation variance | angle-domain comparison |
| NEQR | multi-qubit color words | controlled XOR validated | coverage and word errors | bit-plane image processing and hiding |

Prefer QRDS for fixed-point mono audio and NEQR for the first image bit-plane
experiment. Retain FRQA and FRQI as controlled baselines. QRMA-inspired is
conditional on multichannel need. Do not equate fewer qubits with reduced total
cost; QRDS and scaled FRQA can have identical preparation topology. Controlled
XOR is not arbitrary unknown-state overwrite; angle editing requires maintaining
the intensity interpretation interval. Standalone and combined operation circuit costs are benchmarked separately.
Cover/stego quality, payload, extraction and detectability remain untested
security hypotheses.

Next: separate information-hiding and authentication experiments. Start with
reference-assisted QRDS embedding (eligibility must be agreed or communicated),
and NEQR bit-plane embedding. Define payload positions, receiver assumptions,
extraction failure and distortion before claiming robustness or security.
For a QRDS q-bit word, one valid word per fractional bit is blocked by the guard;
actual eligibility is signal-dependent, not a uniform-codebook capacity claim.
CQRDS, PMQA and QPIE are deferred unless a concrete capability is required.

See [operations](processing/controlled_operations.md) and [resource protocol](processing/benchmark_protocol.md).

