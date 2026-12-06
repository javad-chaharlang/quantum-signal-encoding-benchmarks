# Quantum computing fundamentals

[نسخه فارسی](https://javad-chaharlang.github.io/quantum-signal-lab/fa/fundamentals/)

A university-oriented path from mathematics to circuit design and resource analysis, tailored to audio, imaging and machine learning. Prerequisites: introductory programming and high-school mathematics; Chapter 2 develops linear algebra.

This is a curriculum map, not a claim that planned chapters already exist. Each chapter requires scientific review, executable examples, bilingual parity and strict site builds.

| Chapter | Topic | Scope | Status |
|---|---|---|---|
| 01 | [Introduction to quantum computing](01.md) | Classical/quantum computation; double-slit analogy; superposition/interference; scope and limits | Published |
| 02 | [Mathematical foundations](02.md) | Complex numbers, linear algebra, inner products, eigensystems, tensor products, probability, SVD | Published |
| 03 | [Quantum mechanics for computation](03.md) | Postulates, Born rule, observables, Hamiltonian, Schrödinger evolution, commutators, open systems | Published |
| 04 | [Qubit and state representation](04.md) | Basis, normalization, relative/global phase, Bloch sphere, pure/mixed states, qudits | Published |
| 05 | [Quantum phenomena](05.md) | Superposition, interference, entanglement, coherence, no-cloning, no-signalling | Published |
| 06 | [Multi-qubit systems](06.md) | Registers, Bell/GHZ/W, Schmidt decomposition, bit order, ancilla | Published |
| 07 | [Quantum gates](07.md) | Pauli, H, phase, rotations, controlled gates, Toffoli, Fredkin, Clifford+T | Included in this edition |
| 08 | Quantum circuit design | Composition, reversible logic, uncomputation, oracle, multiplexer, dynamic circuits | Planned |
| 09 | Quantum measurement | Bases, projective/POVM, shots, expectation, intervals, tomography, coverage | Planned |
| 10 | Quantum information theory | Density matrices, partial trace, entropy, fidelity, trace distance, channels, CHSH, Holevo | Planned |
| 11 | Quantum protocols | Teleportation, dense coding, swapping, SWAP/Hadamard tests, BB84/E91 | Planned |
| 12 | Quantum data encoding | Basis, amplitude, angle, phase, feature maps, state preparation, loading and readout | Planned |
| 13 | Fundamental quantum algorithms | Deutsch-Jozsa, BV, Simon, Grover, QFT, QPE, Shor, QAE | Planned |
| 14 | Advanced and hybrid algorithms | VQE/QAOA, HHL, simulation, Trotter, walks, block encoding, QSP/QSVT | Planned |
| 15 | Hardware and architecture | Physical/logical qubits, modalities, connectivity, native gates, T1/T2, NISQ/FTQC | Planned |
| 16 | Quantum noise | Pauli, damping, depolarization, relaxation, readout, SPAM, leakage, crosstalk | Planned |
| 17 | Error mitigation and correction | Readout mitigation, ZNE, PEC, stabilizer/CSS/surface codes, syndrome, thresholds | Planned |
| 18 | Quantum programming | Qiskit, Aer, Sampler/Estimator, transpilation, OpenQASM, simulation, reproducibility | Planned |
| 19 | Complexity and resources | P/BPP/BQP/QMA, query/circuit costs, qubits, depth, T count, state prep, sampling, baselines | Planned |
| 20 | Specialization bridge | Audio, image, QML, AI for Quantum, multimedia security | Planned |

## How to study

Read the explanation and worked example, execute the independent code, then solve exercises before reading solutions. Analytical expectations, sampled simulator results and hardware results are distinct.

[Installation](../start/install.md) · [Original quick start](../start/fundamentals.md)

## Core references

- Nielsen and Chuang, *Quantum Computation and Quantum Information*, 10th anniversary edition, Cambridge University Press, 2010.
- [IBM Quantum Learning: Basics of quantum information](https://quantum.cloud.ibm.com/learning/en/courses/basics-of-quantum-information)
- [MIT Quantum Information Science I](https://openlearninglibrary.mit.edu/courses/course-v1%3AMITx%2B8.370.1x%2B1T2018/about)
- [Qiskit bit ordering](https://quantum.cloud.ibm.com/docs/en/qiskit/bit-ordering)
