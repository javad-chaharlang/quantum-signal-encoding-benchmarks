from qseb.audio.qrma_scaling import evaluate_scaling


def test_scaling_distinguishes_parallel_and_sequential_width():
    rows = evaluate_scaling(channels_list=(2, 4), samples_list=(16,), amplitude_bits=8)
    assert len(rows) == 2
    assert rows[0]["frqa_sequential_peak_qubits"] == 12
    assert rows[0]["qrma_qubits"] == 13
    assert rows[0]["frqa_qubits"] == 24
    assert rows[0]["saving_percent"] > 0
