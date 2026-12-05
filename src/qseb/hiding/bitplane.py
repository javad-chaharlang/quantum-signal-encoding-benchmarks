"""Known-cover addressed LSB embedding; no secret channel or authentication claim."""

from dataclasses import dataclass
from fractions import Fraction

from qiskit import QuantumCircuit

from qseb.audio import (
    QRDSEncodingSpec,
    build_qrds_circuit,
    decode_qrds_counts_with_diagnostics,
    fixed_point_to_twos_complement,
    twos_complement_to_fixed_point,
)
from qseb.image import ImageEncodingSpec, build_neqr_circuit, decode_image_counts
from qseb.processing import apply_addressed_xor, apply_qrds_fractional_toggle


@dataclass(frozen=True)
class Embedding:
    preparation: QuantumCircuit
    circuit: QuantumCircuit
    spec: QRDSEncodingSpec | ImageEncodingSpec
    addresses: tuple[int, ...]
    changed: tuple[int, ...]
    cover: tuple
    stego: tuple
    eligible_count: int
    payload: tuple[int, ...]


def _bits(payload):
    bits = tuple(payload)
    if not bits or any(type(bit) is not int or bit not in (0, 1) for bit in bits):
        raise ValueError("payload must be a nonempty sequence of integer bits")
    return bits


def _addresses(addresses, length, eligible):
    result = tuple(eligible[:length] if addresses is None else addresses)
    if (
        len(result) != length
        or any(type(a) is not int or a not in eligible for a in result)
        or len(set(result)) != length
    ):
        raise ValueError("require enough distinct eligible effective addresses")
    return result


def _toggle(circuit, spec, address):
    if isinstance(spec, QRDSEncodingSpec):
        return apply_qrds_fractional_toggle(circuit, spec, address, 0)
    return apply_addressed_xor(circuit, spec, divmod(address, spec.side), 1)


def _qrds_word(value, spec):
    return fixed_point_to_twos_complement(
        value, integer_bits=spec.integer_bits, fractional_bits=spec.fractional_bits
    )


def embed_qrds(cover, payload, *, integer_bits, fractional_bits, addresses=None):
    """Known-cover LSB substitution on eligible fixed-point samples.

    Exclude both words of the forbidden pair independently of the payload.
    Receiver needs the ordered selected addresses, not the original cover.
    """
    if fractional_bits < 1:
        raise ValueError("embedding requires a fractional bit")
    cover = tuple(cover)
    preparation, spec = build_qrds_circuit(
        cover, integer_bits=integer_bits, fractional_bits=fractional_bits
    )
    words = [_qrds_word(value, spec) for value in cover]
    blocked = (1 << (spec.amplitude_bits - 1)) ^ 1
    eligible = [i for i, word in enumerate(words) if word != blocked]
    return _embed(
        preparation,
        spec,
        words,
        payload,
        addresses,
        eligible,
        lambda word: twos_complement_to_fixed_point(
            word, integer_bits=integer_bits, fractional_bits=fractional_bits
        ),
    )


def embed_neqr(cover, payload, *, intensity_bits=8, addresses=None):
    """Known-cover LSB substitution at row-major NEQR pixel addresses."""
    cover = tuple(tuple(row) for row in cover)
    preparation, spec = build_neqr_circuit(cover, intensity_bits=intensity_bits)
    words = [int(value) for row in cover for value in row]
    return _embed(preparation, spec, words, payload, addresses, list(range(len(words))), int)


def _embed(preparation, spec, words, payload, addresses, eligible, decode):
    payload = _bits(payload)
    addresses = _addresses(addresses, len(payload), eligible)
    changed = tuple(a for a, bit in zip(addresses, payload, strict=True) if words[a] & 1 != bit)
    circuit = preparation.copy()
    stego = words.copy()
    for address in changed:
        circuit = _toggle(circuit, spec, address)
        stego[address] ^= 1
    return Embedding(
        preparation,
        circuit,
        spec,
        addresses,
        changed,
        tuple(decode(word) for word in words),
        tuple(decode(word) for word in stego),
        len(eligible),
        payload,
    )


def reverse_embedding(result: Embedding):
    """Undo the known toggle plan coherently; not blind recovery from a marked state."""
    circuit = result.circuit.copy()
    for address in reversed(result.changed):
        circuit = _toggle(circuit, result.spec, address)
    return circuit


def extract_lsb(counts, spec, addresses):
    """Address-wise majority vote over valid parity observations; ties are erasures."""
    addresses = tuple(addresses)
    if isinstance(spec, QRDSEncodingSpec):
        if spec.fractional_bits < 1:
            raise ValueError("embedding requires a fractional bit")
        decoded, invalid = decode_qrds_counts_with_diagnostics(counts, spec)
        length = spec.num_samples

        def word(value):
            return _qrds_word(value, spec)

    elif isinstance(spec, ImageEncodingSpec) and spec.method == "neqr":
        decoded = decode_image_counts(counts, spec)
        invalid = {}
        length = spec.side**2
        word = int
    else:
        raise ValueError("expected QRDS or NEQR")
    if not addresses:
        raise ValueError("no payload addresses")
    addresses = _addresses(addresses, len(addresses), list(range(length)))
    bits = []
    observations = []
    for address in addresses:
        row = decoded.get(address, {})
        ones = sum(n for value, n in row.items() if word(value) & 1)
        total = sum(row.values())
        bits.append(None if 2 * ones == total else int(2 * ones > total))
        observations.append(total)
    return {
        "bits": tuple(bits),
        "valid_observations": tuple(observations),
        "invalid_code_shots": sum(invalid.values()),
        "invalid_code_shots_selected": sum(invalid.get(a, 0) for a in addresses),
    }


def payload_metrics(expected, recovered):
    """Do not hide missing payload positions in a conditional BER."""
    expected = _bits(expected)
    recovered = tuple(recovered)
    if len(recovered) != len(expected) or any(
        bit is not None and (type(bit) is not int or bit not in (0, 1)) for bit in recovered
    ):
        raise ValueError("invalid recovered payload")
    missing = sum(bit is None for bit in recovered)
    errors = sum(b is not None and a != b for a, b in zip(expected, recovered, strict=True))
    observed = len(expected) - missing
    return {
        "payload_bits": len(expected),
        "observed_bits": observed,
        "error_bits": errors,
        "erased_bits": missing,
        "conditional_ber": Fraction(errors, observed) if observed else None,
        "erasure_rate": Fraction(missing, len(expected)),
        "failure_fraction": Fraction(errors + missing, len(expected)),
    }


def watermark_decision(expected, recovered):
    """Public mark check: mismatch rejects, erasure is inconclusive, all match accepts."""
    metrics = payload_metrics(expected, recovered)
    if metrics["error_bits"]:
        return "reject"
    if metrics["erased_bits"]:
        return "inconclusive"
    return "accept"
