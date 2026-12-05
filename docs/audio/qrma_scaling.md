# QRMA analytical width scaling

This is an analytical register-width comparison, not an execution benchmark.
The legacy saving_percent field compares QRMA width with simultaneous independent
FRQA channels; frqa_sequential_peak_qubits gives the reusable-register comparator.
The total logical preparation and readout costs must be considered separately.

Run `python examples/audio/reproduce_qrma_scaling.py`.
