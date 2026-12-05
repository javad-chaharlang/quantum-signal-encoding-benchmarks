# Small amplitude-state QFT and Haar baselines

These are not transforms of the sample-value register in QRDA, FRQA, QRDS or NEQR. An amplitude-state preparation uses

$$|\psi_x\rangle=\sum_{j=0}^{N-1}\frac{x_j}{\|x\|_2}|j\rangle.$$

The norm is classical side information. Generic StatePreparation has a cost; no QRAM or efficient loader is assumed. The positive-exponent QFT convention is

$$F_{kj}=N^{-1/2}\exp(2\pi i k j/N).$$

Therefore the reference is NumPy's inverse FFT multiplied by the square root of N. The orthonormal Haar transform uses a scaling row followed by coarse-to-fine detail rows. Its independent reference is the pairwise pyramid of sums and differences divided by the square root of two. Dense Haar synthesis is intentionally restricted to length 16; this is a correctness baseline, not a scalable algorithm.

```python
from qiskit.quantum_info import Statevector
from qseb.processing.transforms import prepare_amplitude_signal, apply_amplitude_transform

circuit, norm = prepare_amplitude_signal([1, 2, -1, 0])
transformed = apply_amplitude_transform(circuit, "haar")
print(Statevector.from_instruction(transformed).data * norm)
```

The coefficients shown require simulator state access. Computational-basis shots reveal magnitudes squared, not signed or complex coefficients. Full classical reconstruction has a measurement cost. Tests compare complete unitary matrices, independent complex references and inverse reconstruction. The report separates generic preparation, standalone transform and combined transpiled resources.

Run `python examples/processing/generate_transform_report.py --output artifacts/transform_validation.json` after editable installation. This is a development baseline; tagged v0.6.0 does not contain this API.
