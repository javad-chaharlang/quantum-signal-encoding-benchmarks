import pytest

from qseb.audio.qrma_encoding import QRMAEncodingSpec, build_qrma_circuit, decode_twos, encode_twos


def test_twos():
    assert encode_twos(-4, 3) == 4
    assert decode_twos(4, 3) == -4
    assert decode_twos(3, 3) == 3


@pytest.mark.parametrize("audio", [[], [[]], [[1], [1, 2]], [[4]], [[-5]], [[True]]])
def test_invalid_audio(audio):
    with pytest.raises((TypeError, ValueError)):
        build_qrma_circuit(audio)


@pytest.mark.parametrize("dimensions", [(0, 2, 3), (2, 0, 3), (2, 2, 0), (True, 2, 3)])
def test_invalid_dimensions(dimensions):
    with pytest.raises(ValueError):
        QRMAEncodingSpec(*dimensions)


def test_qrma_registers():
    circuit, spec = build_qrma_circuit([[1, -2], [-1, 2]])
    assert spec.channels == 2
    assert spec.samples_per_channel == 2
    assert circuit.num_qubits == spec.total_qubits == 5
