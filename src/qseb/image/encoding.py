"""Independent FRQI and NEQR baselines for square power-of-two grayscale images."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import asin, isfinite, pi, sqrt
from numbers import Integral

from qiskit import QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator


@dataclass(frozen=True, slots=True)
class ImageEncodingSpec:
    side: int
    intensity_bits: int
    method: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.side, int)
            or isinstance(self.side, bool)
            or self.side < 2
            or self.side & (self.side - 1)
        ):
            raise ValueError("side must be a power of two and at least two")
        if (
            not isinstance(self.intensity_bits, int)
            or isinstance(self.intensity_bits, bool)
            or not 1 <= self.intensity_bits <= 16
        ):
            raise ValueError("intensity_bits must be between 1 and 16")
        if self.method not in ("frqi", "neqr"):
            raise ValueError("unsupported image method")

    @property
    def position_bits(self) -> int:
        return 2 * (self.side - 1).bit_length()

    @property
    def color_qubits(self) -> int:
        return 1 if self.method == "frqi" else self.intensity_bits

    @property
    def total_qubits(self) -> int:
        return self.position_bits + self.color_qubits

    @property
    def max_intensity(self) -> int:
        return (1 << self.intensity_bits) - 1


def _validate_image(image, intensity_bits, method):
    rows = tuple(tuple(row) for row in image)
    spec = ImageEncodingSpec(len(rows), intensity_bits, method)
    if any(len(row) != spec.side for row in rows):
        raise ValueError("expected a square grayscale image")
    for row in rows:
        for value in row:
            if not isinstance(value, Integral) or isinstance(value, bool):
                raise TypeError("intensity values must be integers")
            if not 0 <= value <= spec.max_intensity:
                raise ValueError("intensity outside representable range")
    return spec, [int(value) for row in rows for value in row]


def _address_operation(circuit, spec, address, operation):
    controls = list(circuit.qubits[spec.color_qubits :])
    zeros = [qubit for bit, qubit in enumerate(controls) if not address & (1 << bit)]
    for qubit in zeros:
        circuit.x(qubit)
    if spec.method == "frqi":
        gate = RYGate(float(operation)).control(len(controls), annotated=False)
        circuit.append(gate, [*controls, 0])
    else:
        for bit in range(spec.color_qubits):
            if operation & (1 << bit):
                circuit.mcx(controls, circuit.qubits[bit])
    for qubit in reversed(zeros):
        circuit.x(qubit)


def _build(image, intensity_bits, method):
    spec, values = _validate_image(image, intensity_bits, method)
    color = QuantumRegister(spec.color_qubits, "color")
    position = QuantumRegister(spec.position_bits, "position")
    circuit = QuantumCircuit(color, position, name=method.upper())
    circuit.h(position)
    for address, value in enumerate(values):
        if value:
            operation = pi * value / spec.max_intensity if method == "frqi" else value
            _address_operation(circuit, spec, address, operation)
    return circuit, spec


def build_frqi_circuit(
    image: Sequence[Sequence[int]], *, intensity_bits: int = 8
) -> tuple[QuantumCircuit, ImageEncodingSpec]:
    """Encode intensity v as theta=pi*v/(2*max_intensity)."""
    return _build(image, intensity_bits, "frqi")


def build_neqr_circuit(
    image: Sequence[Sequence[int]], *, intensity_bits: int = 8
) -> tuple[QuantumCircuit, ImageEncodingSpec]:
    """Encode intensity as an unsigned computational-basis word."""
    return _build(image, intensity_bits, "neqr")


def _check_circuit(circuit, spec):
    if circuit.num_clbits or circuit.num_qubits != spec.total_qubits:
        raise ValueError("expected an unmeasured circuit matching the image specification")


def exact_image_probabilities(
    circuit: QuantumCircuit, spec: ImageEncodingSpec, *, atol: float = 1e-12
) -> dict[tuple[int, int], float]:
    """Return joint probabilities (row-major address, measured color word)."""
    _check_circuit(circuit, spec)
    if not isfinite(atol) or atol < 0:
        raise ValueError("atol must be finite and nonnegative")
    mask = (1 << spec.color_qubits) - 1
    probabilities = Statevector.from_instruction(circuit).probabilities()
    return {
        (index >> spec.color_qubits, index & mask): float(p)
        for index, p in enumerate(probabilities)
        if p > atol
    }


def simulate_image_counts(
    circuit: QuantumCircuit,
    *,
    shots: int = 4096,
    seed_simulator: int = 42,
    seed_transpiler: int = 42,
    optimization_level: int = 1,
    simulator: AerSimulator | None = None,
) -> dict[str, int]:
    if not isinstance(shots, int) or isinstance(shots, bool) or shots < 1:
        raise ValueError("shots must be a positive integer")
    if circuit.num_clbits:
        raise ValueError("pass an unmeasured circuit")
    backend = simulator if simulator is not None else AerSimulator()
    compiled = transpile(
        circuit.measure_all(inplace=False),
        backend,
        optimization_level=optimization_level,
        seed_transpiler=seed_transpiler,
    )
    result = backend.run(compiled, shots=shots, seed_simulator=seed_simulator).result()
    return dict(result.get_counts())


def decode_image_counts(
    counts: Mapping[str, int], spec: ImageEncodingSpec
) -> dict[int, Counter[int]]:
    decoded: dict[int, Counter[int]] = defaultdict(Counter)
    mask = (1 << spec.color_qubits) - 1
    for raw, count in counts.items():
        compact = raw.replace(" ", "")
        if len(compact) != spec.total_qubits or set(compact) - {"0", "1"}:
            raise ValueError("invalid image measurement bitstring")
        if not isinstance(count, Integral) or isinstance(count, bool):
            raise TypeError("measurement counts must be integers")
        if count < 0:
            raise ValueError("measurement counts cannot be negative")
        if count:
            index = int(compact, 2)
            decoded[index >> spec.color_qubits][index & mask] += int(count)
    return dict(decoded)


def reconstruct_image(counts: Mapping[str, int], spec: ImageEncodingSpec) -> list[list[int]]:
    """NEQR uses modal words; FRQI estimates intensity from conditional P(color=1)."""
    decoded = decode_image_counts(counts, spec)
    pixels = []
    for address in range(spec.side**2):
        frequencies = decoded.get(address)
        if not frequencies:
            raise ValueError(f"no measurement for pixel address {address}")
        if spec.method == "frqi":
            p = frequencies.get(1, 0) / sum(frequencies.values())
            value = round(2 * spec.max_intensity * asin(sqrt(p)) / pi)
        else:
            value = min(frequencies, key=lambda word: (-frequencies[word], word))
        pixels.append(value)
    return [pixels[start : start + spec.side] for start in range(0, len(pixels), spec.side)]


def apply_pixel_operation(
    circuit: QuantumCircuit,
    spec: ImageEncodingSpec,
    row: int,
    column: int,
    operation: int | float,
) -> QuantumCircuit:
    """Append local RY (FRQI, radians) or word XOR (NEQR) to the prepared circuit.

    FRQI rotation is unitary for any finite angle, but the intensity inverse
    is unambiguous only when resulting theta stays in [0, pi/2].
    """
    _check_circuit(circuit, spec)
    for coordinate in (row, column):
        if (
            not isinstance(coordinate, int)
            or isinstance(coordinate, bool)
            or not 0 <= coordinate < spec.side
        ):
            raise ValueError("pixel coordinate outside image")
    if spec.method == "neqr":
        if (
            not isinstance(operation, int)
            or isinstance(operation, bool)
            or not 0 <= operation <= spec.max_intensity
        ):
            raise ValueError("XOR mask outside color word")
    elif not isfinite(operation):
        raise ValueError("rotation must be finite")
    edited = circuit.copy()
    if operation:
        _address_operation(edited, spec, row * spec.side + column, operation)
    return edited
