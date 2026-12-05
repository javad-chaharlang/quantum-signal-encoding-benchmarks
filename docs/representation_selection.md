# Provisional cross-modal representation selection

This is a qualitative, task-driven matrix, not an experimental superiority ranking.
The matched comparison report gives small-case resource/readout evidence; further
security-specific tests belong to later phases.

| Method | Information | Local operation on prepared state | Readout limitation | Candidate use |
|---|---|---|---|---|
| QRDA | unsigned amplitude words; offset | controlled word XOR planned | address coverage | unsigned audio comparator |
| FRQA | signed integer words | controlled word XOR planned | address coverage | signed audio comparator |
| QRDS | signed fixed-point words | controlled fractional-word XOR planned | coverage and invalid code handling | fractional audio embedding experiments |
| QRMA-inspired | signed words, channel/time | controlled XOR validated | joint address coverage and preparation | multichannel tasks only |
| FRQI | one color qubit, angle | controlled RY validated | coverage and conditional estimation variance | angle-domain comparison |
| NEQR | multi-qubit color words | controlled XOR validated | coverage and word errors | bit-plane image processing and hiding |

Prefer QRDS for fixed-point mono audio and NEQR for the first image bit-plane
experiment. Retain FRQA and FRQI as controlled baselines. QRMA-inspired is
conditional on multichannel need. Do not equate fewer qubits with reduced total
cost; QRDS and scaled FRQA can have identical preparation topology. Controlled
XOR is not arbitrary unknown-state overwrite; angle editing requires maintaining
the intensity interpretation interval. Cover/stego quality, payload, extraction,
detectability, and circuit cost are still untested security hypotheses.

Next: validate shared address-controlled audio operations and a cross-modal
processing protocol, then design separate information-hiding and authentication
experiments. CQRDS, PMQA and QPIE are deferred unless a concrete capability is
required.
