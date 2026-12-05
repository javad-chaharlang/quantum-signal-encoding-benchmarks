# API reference and source

[نسخه فارسی این صفحه](https://javad-chaharlang.github.io/quantum-signal-lab/fa/api/)


Open the versioned source for signatures, parameters and function contracts.

| Module | API |
|---|---|
| [QRDA](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/qrda_encoding.py) | build_qrda_circuit, simulate_qrda_counts, reconstruct_qrda_signal |
| [FRQA](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/frqa_encoding.py) | build_frqa_circuit, simulate_frqa_counts, reconstruct_frqa_signal |
| [QRDS](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/qrds_encoding.py) | build_qrds_circuit, simulate_qrds_counts, reconstruct_qrds_signal |
| [QRMA](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/qrma_encoding.py) | build_qrma_circuit, simulate_qrma_counts, reconstruct_qrma_signal |
| [Image](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/image/encoding.py) | build_frqi_circuit, build_neqr_circuit, reconstruct_image, apply_pixel_operation |
| [Processing](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/processing/word_operations.py) | apply_addressed_xor, apply_addressed_word_swap, apply_qrds_fractional_toggle |

## Common API contracts

| Family | Input | Output and constraint |
|---|---|---|
| build_*_circuit | samples/image and register settings | unmeasured circuit and specification |
| simulate_*_counts | circuit, positive shots, seeds | raw bitstring counts |
| exact_*_probabilities | circuit and matching spec | ideal probability mapping |
| decode_*_counts | counts and spec | address-grouped frequencies |
| reconstruct_* | counts and spec | classical samples; missing effective address raises an error |
| apply_addressed_xor | circuit, spec, address, mask | new circuit; QRDS requires guarded alternative |
| apply_addressed_word_swap | circuit, spec, address, two encoded words | local reversible permutation |
| apply_pixel_operation | circuit, spec, row, column, operation | FRQI: RY radians; NEQR: XOR mask |

QRDS accepts exact-grid inputs; strict decode rejects its excluded word. The opt-in diagnostic decoder reports invalid outcomes. QRMA addresses are (channel,time), NEQR addresses (row,column). FRQI reconstruction estimates intensity. See the linked source for precise signatures.
