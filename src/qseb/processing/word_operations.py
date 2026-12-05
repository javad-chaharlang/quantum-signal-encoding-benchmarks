"""Reversible word operations; do not measure or re-prepare the input signal."""

from __future__ import annotations

from qiskit import QuantumCircuit

from qseb.audio import FRQAEncodingSpec, QRDAEncodingSpec, QRDSEncodingSpec, QRMAEncodingSpec
from qseb.image import ImageEncodingSpec

WordSpec = (
    QRDAEncodingSpec | FRQAEncodingSpec | QRDSEncodingSpec | QRMAEncodingSpec | ImageEncodingSpec
)
Address = int | tuple[int, int]


def _integer(value: int, limit: int, label: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value < limit:
        raise ValueError(f"{label} outside valid range")
    return value


def _layout(circuit: QuantumCircuit, spec: WordSpec, address: Address) -> tuple[int, int]:
    if isinstance(spec, ImageEncodingSpec):
        if spec.method != "neqr":
            raise ValueError("FRQI is angle encoded; use the existing pixel rotation API")
        if not isinstance(address, tuple) or len(address) != 2:
            raise ValueError("image address must be (row, column)")
        row = _integer(address[0], spec.side, "row")
        column = _integer(address[1], spec.side, "column")
        width = spec.color_qubits
        index = row * spec.side + column
        registers = [("color", width), ("position", spec.position_bits)]
    elif isinstance(spec, QRMAEncodingSpec):
        if not isinstance(address, tuple) or len(address) != 2:
            raise ValueError("QRMA address must be (channel, time)")
        channel = _integer(address[0], spec.channels, "channel")
        time = _integer(address[1], spec.samples_per_channel, "time")
        width = spec.amplitude_bits
        index = channel | (time << spec.channel_bits)
        registers = [
            ("amplitude", width),
            ("channel", spec.channel_bits),
            ("time", spec.time_bits),
        ]
    elif isinstance(spec, (QRDAEncodingSpec, FRQAEncodingSpec, QRDSEncodingSpec)):
        if not isinstance(address, int):
            raise ValueError("mono audio address must be an integer")
        index = _integer(address, spec.num_samples, "sample")
        width = spec.amplitude_bits
        if isinstance(spec, QRDSEncodingSpec):
            registers = [("amplitude", width), ("position", spec.position_bits)]
        else:
            registers = [("amplitude", width), ("time", spec.time_bits)]
    else:
        raise TypeError("unsupported basis-word specification")

    actual = [(reg.name, len(reg)) for reg in circuit.qregs]
    if circuit.num_clbits or actual != registers or circuit.num_qubits != spec.total_qubits:
        raise ValueError("expected an unmeasured circuit with the original register layout")
    if any(item.operation.name in ("measure", "reset", "initialize") for item in circuit.data):
        raise ValueError("nonunitary input circuit is not supported")
    return width, index


def _controlled_flip(circuit, target, controls, control_word):
    zeros = [qubit for bit, qubit in enumerate(controls) if not control_word & (1 << bit)]
    for qubit in zeros:
        circuit.x(qubit)
    if len(controls) == 1:
        circuit.cx(controls[0], target)
    else:
        circuit.mcx(controls, target)
    for qubit in reversed(zeros):
        circuit.x(qubit)


def _xor(circuit, width, address, mask):
    controls = list(range(width, circuit.num_qubits))
    for bit in range(width):
        if mask & (1 << bit):
            _controlled_flip(circuit, bit, controls, address)


def _adjacent_swap(circuit, width, address, first, second):
    bit = (first ^ second).bit_length() - 1
    controls = [i for i in range(circuit.num_qubits) if i != bit]
    full_word = (address << width) | first
    control_word = sum(((full_word >> q) & 1) << i for i, q in enumerate(controls))
    _controlled_flip(circuit, bit, controls, control_word)


def _swap(circuit, width, address, first, second):
    # A Gray path followed by its reverse (excluding the final edge) exchanges
    # only the endpoints and restores every intermediate computational word.
    edges = []
    current = first
    for bit in range(width):
        if (first ^ second) & (1 << bit):
            following = current ^ (1 << bit)
            edges.append((current, following))
            current = following
    for left, right in edges + edges[-2::-1]:
        _adjacent_swap(circuit, width, address, left, right)


def apply_addressed_xor(
    circuit: QuantumCircuit, spec: WordSpec, address: Address, mask: int
) -> QuantumCircuit:
    """XOR a binary word at one effective address, preserving other addresses.

    QRDS is deliberately excluded: arbitrary XOR need not preserve its valid
    fixed-point subspace. This operation is not an unknown-word overwrite.
    """
    width, index = _layout(circuit, spec, address)
    if isinstance(spec, QRDSEncodingSpec):
        raise ValueError("QRDS requires a range-preserving operation")
    _integer(mask, 1 << width, "mask")
    edited = circuit.copy()
    _xor(edited, width, index, mask)
    return edited


def apply_addressed_word_swap(
    circuit: QuantumCircuit,
    spec: WordSpec,
    address: Address,
    first: int,
    second: int,
) -> QuantumCircuit:
    """Exchange two encoded words at one address, fixing every other basis word.

    Inputs are encoded integer words, not signed or physical amplitudes.
    QRDS endpoints must exclude its forbidden most-negative word.
    """
    width, index = _layout(circuit, spec, address)
    _integer(first, 1 << width, "first word")
    _integer(second, 1 << width, "second word")
    if isinstance(spec, QRDSEncodingSpec) and (1 << (width - 1)) in (first, second):
        raise ValueError("QRDS forbidden word cannot be a swap endpoint")
    edited = circuit.copy()
    _swap(edited, width, index, first, second)
    return edited


def apply_qrds_fractional_toggle(
    circuit: QuantumCircuit, spec: QRDSEncodingSpec, address: int, bit: int
) -> QuantumCircuit:
    """Toggle one fractional bit except for the forbidden-code pair.

    First XOR the addressed bit, then undo the single transposition containing
    the forbidden word. The net permutation fixes both words in that pair
    and preserves the entire valid QRDS subspace, even for superpositions.
    It is self-inverse, but it does not guarantee a toggle for every sample.
    """
    if not isinstance(spec, QRDSEncodingSpec):
        raise TypeError("expected QRDS specification")
    width, index = _layout(circuit, spec, address)
    _integer(bit, spec.fractional_bits, "fractional bit")
    edited = circuit.copy()
    forbidden = 1 << (width - 1)
    _xor(edited, width, index, 1 << bit)
    _adjacent_swap(edited, width, index, forbidden, forbidden ^ (1 << bit))
    return edited
