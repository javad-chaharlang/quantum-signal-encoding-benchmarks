from qseb.audio.multichannel import create_stereo_example
from qseb.audio.qrma_benchmark import compare_qrma_frqa, qrma_qubit_cost


def test_multichannel_structure():
    audio = create_stereo_example()
    assert audio.channels == 2
    assert audio.samples_per_channel == 4


def test_qrma_cost():
    cost = qrma_qubit_cost(channels=2, samples=4, amplitude_bits=3)
    assert cost["channel_qubits"] == 1
    assert cost["time_qubits"] == 2
    assert cost["total_qubits"] == 6


def test_matched_comparison_distinguishes_peak_and_parallel_width():
    comparison = compare_qrma_frqa(create_stereo_example().samples, 3)
    assert comparison["qrma"]["qubits"] == 6
    assert comparison["frqa_sequential_peak_qubits"] == 5
    assert comparison["frqa_parallel_total_qubits"] == 10
    assert comparison["qrma"]["cx"] > 0
    assert comparison["frqa_sequential_total_cx"] > 0
