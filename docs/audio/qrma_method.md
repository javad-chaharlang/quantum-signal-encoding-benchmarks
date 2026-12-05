# QRMA-inspired multichannel basis encoding

Primary reference: E. Şahin and İ. Yilmaz, "QRMA: quantum representation of
multichannel audio", Quantum Information Processing 18, 209 (2019).
https://doi.org/10.1007/s11128-019-2317-3

The accessible publisher abstract confirms three computational-basis registers
for signed amplitude, channel and time. The full primary text was not accessible
during recovery. This is a declared independent baseline, not a reproduction of
the paper's worked example or its precise circuit protocol.

For a rectangular C-channel, T-sample signal, with q signed amplitude bits, use
b=max(1,ceil(log2(C))) channel bits and l=max(1,ceil(log2(T))) time bits.
Prepare the uniform address superposition over 2^(b+l) addresses, and write the
two's-complement amplitude word under joint channel/time controls. Unused
addresses retain zero amplitude. The Qiskit qubit order is amplitude, channel,
time (little-endian within each register).

The target state is

```math
|\psi\rangle = 2^{-(b+l)/2} \sum_{t=0}^{2^l-1}\sum_{c=0}^{2^b-1}
|a_{c,t}\rangle|c\rangle|t\rangle.
```

Validation compares the full complex state with an independently assembled
statevector, reconstructs actual Aer shot counts, and tests address-local
reversible XOR and its inverse. A classical dictionary is not evidence of quantum
reconstruction. The legacy map helpers are only classical reference utilities.

Run:

```bash
python examples/audio/reproduce_qrma_baseline.py
python examples/audio/reproduce_qrma_state.py
python examples/audio/reproduce_multichannel_audio.py
python examples/audio/reproduce_qrma_scaling.py
```

The shot examples use 4096 shots and seed 42 for simulator and transpiler.
Missing effective addresses raise an error; no default-zero imputation is used.
The address-controlled XOR is an operation on a prepared state, not an arbitrary
overwrite or a security scheme. Results are simulator-only and small-scale.
