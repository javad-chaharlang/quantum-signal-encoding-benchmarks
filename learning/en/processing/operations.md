# Coherent operations

[نسخه فارسی این صفحه](https://javad-chaharlang.github.io/quantum-signal-lab/fa/processing/operations/)


Address-controlled XOR applies only at the selected effective address, and applying it twice is identity. Exact word swaps use a Gray path with 2d−1 controlled flips for Hamming distance d>0. QRDS excludes one word: guarded toggling fixes the forbidden pair. It is not arbitrary unknown-state overwrite.

$$|w,a\rangle\mapsto |w\oplus m,a\rangle\quad(a=a_0).$$

```python
from qseb.audio import build_qrds_circuit, reconstruct_qrds_signal, simulate_qrds_counts
from qseb.processing import apply_qrds_fractional_toggle

circuit, spec = build_qrds_circuit([-0.75, 0.25, 0.5], integer_bits=0, fractional_bits=2)
edited = apply_qrds_fractional_toggle(circuit, spec, 1, 0)
print(reconstruct_qrds_signal(simulate_qrds_counts(edited), spec))
```

The expected output is [-0.75, 0, 0.5]. The first sample would be blocked if toggled at bit zero. FRQI uses a local RY and its inverse; the resulting angle must stay in the intensity interval for reconstruction. See the [actual eight-case report](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.6.0/processing_validation.json) and [operation theory](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/processing/controlled_operations.md).

**Exercise:** apply the same toggle twice and compare complex-state fidelity.

## Reversible operation model

$$U_{a_0,m}=\sum_{a\ne a_0}I\otimes |a\rangle\langle a|+X_m\otimes |a_0\rangle\langle a_0|,\quad U_{a_0,m}^2=I.$$

Here X_m denotes bitwise XOR by mask m. The Gray path 001→011→111, followed by the reverse first edge, transposes the endpoints while fixing 011. For three-bit QRDS, the excluded word is 100; guarding bit zero fixes {100,101}. The guard can block a valid write and still consume gates. FRQI uses a local RY(δ) followed by RY(−δ) to restore the state. See the [benchmark metrics](../research/benchmarks.md) and the published evidence for independent versus combined CX cost.
