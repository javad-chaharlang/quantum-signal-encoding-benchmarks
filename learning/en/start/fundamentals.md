# Quantum fundamentals

[نسخه فارسی این صفحه](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/fa/start/fundamentals/)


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
