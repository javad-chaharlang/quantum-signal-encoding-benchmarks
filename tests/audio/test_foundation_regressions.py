"""Regression checks shared by the existing audio foundations."""

from fractions import Fraction

import pytest

from qseb.audio import (
    AudioEncodingSpec,
    FRQAEncodingSpec,
    QRDAEncodingSpec,
    QRDSEncodingSpec,
    build_basis_encoded_audio_circuit,
    build_frqa_circuit,
    build_qrda_circuit,
    decode_frqa_counts,
    decode_measurement_counts,
    decode_qrda_counts,
    decode_qrds_counts,
    decode_qrds_counts_with_diagnostics,
    reconstruct_frqa_signal,
    reconstruct_from_counts,
    reconstruct_qrda_signal,
)


@pytest.mark.parametrize(
    "builder", [build_basis_encoded_audio_circuit, build_qrda_circuit, build_frqa_circuit]
)
def test_boolean_samples_are_not_amplitudes(builder):
    with pytest.raises(TypeError, match="integers"):
        builder([True, False])


@pytest.mark.parametrize(
    ("decoder", "spec"),
    [
        (decode_measurement_counts, AudioEncodingSpec(2, 2, 1)),
        (decode_qrda_counts, QRDAEncodingSpec(2, 2, 1)),
        (decode_frqa_counts, FRQAEncodingSpec(2, 2, 1)),
        (decode_qrds_counts, QRDSEncodingSpec(2, 1, 0, 1)),
    ],
)
def test_measurement_counts_are_integral_and_positive(decoder, spec):
    assert decoder({"001": 0}, spec) == {}
    with pytest.raises(TypeError, match="integers"):
        decoder({"001": 1.5}, spec)


@pytest.mark.parametrize(
    ("reconstruct", "spec"),
    [
        (reconstruct_from_counts, AudioEncodingSpec(2, 2, 1)),
        (reconstruct_qrda_signal, QRDAEncodingSpec(2, 2, 1)),
        (reconstruct_frqa_signal, FRQAEncodingSpec(2, 2, 1)),
    ],
)
def test_zero_counts_do_not_create_coverage(reconstruct, spec):
    with pytest.raises(ValueError):
        reconstruct({"001": 1, "101": 0}, spec)


def test_qrds_noise_diagnostics_preserve_shot_accounting():
    spec = QRDSEncodingSpec(2, 1, 0, 1)
    counts = {"001": 5, "010": 2, "101": 3, "110": 4}
    with pytest.raises(ValueError):
        decode_qrds_counts(counts, spec)

    valid, invalid = decode_qrds_counts_with_diagnostics(counts, spec)
    assert valid == {0: {Fraction(1): 5}, 1: {Fraction(1): 3}}
    assert invalid == {0: 2, 1: 4}
    assert sum(sum(row.values()) for row in valid.values()) + sum(invalid.values()) == 14
