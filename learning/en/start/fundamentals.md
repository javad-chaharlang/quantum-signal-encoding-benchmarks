# Quantum fundamentals

[Full quantum fundamentals curriculum](../fundamentals/index.md) — this page remains the original quick reference.

[نسخه فارسی این صفحه](https://javad-chaharlang.github.io/quantum-signal-lab/fa/start/fundamentals/)


A qubit has complex amplitudes whose squared magnitudes are probabilities. Hadamards create a uniform address superposition. When a q-bit word w occupies the low-order qubits and a is the address, the basis index is j.

$$|\psi\rangle=\alpha|0\rangle+\beta|1\rangle,\qquad |\alpha|^2+|\beta|^2=1.$$

$$H^{\otimes n}|0\rangle^{\otimes n}=2^{-n/2}\sum_{a=0}^{2^n-1}|a\rangle.$$

$$j=w+2^q a.$$

## First circuit

```python
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

circuit = QuantumCircuit(2)
circuit.h(1)
circuit.cx(1, 0)
print(circuit.draw(output="text"))
print(Statevector.from_instruction(circuit).probabilities_dict())
```

The outcomes 00 and 11 each have probability 1/2. Qiskit displays the lowest-index qubit on the right. Controlled X writes a binary word at selected addresses; temporary X gates realize open controls. FRQI instead uses controlled RY. A classical sample value is not a quantum probability amplitude in basis encoding.

**Exercise:** use three qubits and predict the four supported outcomes when H is applied to qubits 1 and 2, then CX(1,0).

## Gates and the cost of readout

$$X=\begin{bmatrix}0&1\\1&0\end{bmatrix},\quad H=\frac1{\sqrt2}\begin{bmatrix}1&1\\1&-1\end{bmatrix}.$$

$$R_y(\theta)=\begin{bmatrix}\cos(\theta/2)&-\sin(\theta/2)\\\sin(\theta/2)&\cos(\theta/2)\end{bmatrix}.$$

$$E[M_{\mathrm{missing}}]=L(1-1/K)^S,\qquad S\geq K\ln(L/\delta).$$

Hadamards on the address register create equal amplitudes. Address-controlled gates then write the value register, which is not the same as encoding the signal as quantum-state amplitudes. With L effective addresses in a uniform box of K addresses, S independent measurements leave the expected number of unseen addresses above. The sufficient shot bound follows from the union bound for coverage failure probability at most δ. It guarantees coverage, not exact noisy readout or FRQI precision.

**Exercise:** for L=5, K=8, δ=0.01, round up 8 ln(500) to 50. Compare with the exact dynamic-programming result.

```python
from qseb.benchmarks.address_coverage import minimum_address_shots

print(minimum_address_shots(5, 8, 0.99))
```
