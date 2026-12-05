# Audio representation suitability — initial selection matrix

This is a qualitative, model-derived selection aid, not a new experimental ranking.
The QRDA, FRQA and QRDS baselines are supported by prior repository results and
fresh regression tests; QRMA-inspired encoding by independent synthetic tests.

| Method | Encoded values | Address space | Candidate local modification | Readout |
|---|---|---|---|---|
| QRDA | unsigned words; offset for signed input | time | address-controlled word XOR (validated) | modal word per observed time |
| FRQA | signed two's-complement words | time | address-controlled word XOR (validated) | modal signed word |
| QRDS | signed fixed-point words, symmetric paper range | position | range-preserving fractional toggle and word swap validated | modal valid word; invalid-code diagnostics |
| QRMA-inspired | signed two's-complement words | channel and time | reversible joint-address XOR tested | modal signed word per observed address |

At matched grid and widths QRDS and scaled FRQA can share the same preparation
topology; fractional semantics are not an automatic quantum resource advantage.
For QRMA, compare sequential FRQA peak width as well as parallel aggregate
width, all loading gates, padding, shot coverage and reconstruction error.
The QRMA paper's full text remains unavailable, so no paper-protocol equivalence
is asserted.

Selection for the next information-hiding experiments: QRDS for fixed-point mono audio
and the QRMA-inspired model only when multichannel access is required. This is
a provisional experimental choice, not a security or efficiency claim.
CQRDS and PMQA are conditional extensions. Broader matched noise and shot studies
remain future work. Independent FRQI and NEQR image baselines were validated in v0.5.0. See the [cross-modal matrix](../representation_selection.md).
