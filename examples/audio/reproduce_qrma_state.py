from qseb.audio import (
    apply_qrma_sample_xor,
    build_qrma_circuit,
    exact_qrma_probabilities,
    reconstruct_qrma_signal,
    simulate_qrma_counts,
)

audio = [[1, -2, 3, 0], [-1, 2, -3, 1]]
circuit, spec = build_qrma_circuit(audio)
print(spec)
print("State probabilities:", exact_qrma_probabilities(circuit, spec))
print("Reconstruction:", reconstruct_qrma_signal(simulate_qrma_counts(circuit), spec))
edited = apply_qrma_sample_xor(circuit, spec, 1, 2, 0b100)
print("Edited:", reconstruct_qrma_signal(simulate_qrma_counts(edited), spec))
