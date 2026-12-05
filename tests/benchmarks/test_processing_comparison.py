import pytest

from qseb.benchmarks.processing_comparison import compare_processing_operations


def test_all_processing_examples_and_resources():
    report = compare_processing_operations()
    assert len(report) == 8
    for case in report.values():
        assert case["target_state_fidelity"] == pytest.approx(1.0, abs=1e-10)
        assert case["inverse_state_fidelity"] == pytest.approx(1.0, abs=1e-10)
        assert case["standalone_operation"]["cx"] > 0
        assert case["combined"]["qubits"] == case["preparation"]["qubits"]
        assert case["combined_minus_preparation"]["cx"] == (
            case["combined"]["cx"] - case["preparation"]["cx"]
        )
    assert report["qrds_blocked_toggle"]["changed"] is False
    assert report["qrds_blocked_toggle"]["unchanged_state_fidelity"] == pytest.approx(1.0)
    assert report["qrds_guarded_toggle"]["changed"] is True
