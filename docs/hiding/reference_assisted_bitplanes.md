# QRDS and NEQR reference-assisted bit-plane baseline

## Threat and receiver model

The sender knows the classical cover and payload; it prepares a quantum representation, then applies controlled toggles only where the known original parity differs from the payload. This is not arbitrary unknown-state overwrite. The receiver knows the ordered address list and representation metadata, not necessarily the cover. Address selection is public and deterministic by default. There is no encryption, secret key, authentication or undetectability guarantee.

$$w'_a=w_a\oplus (b_a\oplus(w_a\bmod 2)),\qquad \hat b_a=\operatorname{majority}(w_a'\bmod 2).$$

A QRDS address is eligible only when its two-word fractional-bit pair does not contain the excluded code. With width q, the forbidden code is 2^(q−1) and the blocked valid neighbor is 2^(q−1) XOR 1. Exclude that neighbor even if its parity happens to match the requested bit. NEQR uses row-major pixel addresses and has no forbidden word.

## Separate applications

- Steganography experiment: recover a supplied payload; report effective selected bits, changed addresses, eligibility and side information. No claim that an observer cannot detect it.
- Watermark experiment: compare recovered bits with a predetermined public mark. Reject on any mismatch, report inconclusive on erasure without mismatch, accept only complete match. This is a functional detection baseline, not cryptographic content authentication; replay and unrelated edits can pass.

Missing, tied and invalid observations are explicitly recorded. Conditional BER divides wrong bits by observed decisions, erasure rate divides undecided bits by payload length, and failure fraction counts both wrong and erased bits. Distortion compares known classical cover and target; state fidelity and inverse are separate. Report logical/transpiled resource counts for preparation, standalone toggle plan and combined circuit.

```python
from qseb.hiding import embed_qrds, extract_lsb
from qseb.audio import simulate_qrds_counts

result = embed_qrds([-0.75, 0, 0.25, 0.5], [1, 0, 1],
                    integer_bits=0, fractional_bits=2)
print(result.addresses, result.stego)
print(extract_lsb(simulate_qrds_counts(result.circuit), result.spec, result.addresses))
```

This is a development baseline, not yet included in tagged v0.6.0. Larger signal collections, matched classical detection, a blind steganalysis threat model and broader noise studies remain required before security-oriented conclusions.
