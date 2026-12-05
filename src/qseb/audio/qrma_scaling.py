"""Analytical width comparison, not a gate-cost or runtime benchmark."""

from qseb.audio.qrma_benchmark import frqa_multichannel_cost, qrma_qubit_cost, required_bits


def evaluate_scaling(
    channels_list=(2, 4, 8, 16, 32),
    samples_list=(16, 32, 64),
    amplitude_bits=8,
):
    results = []
    for channels in channels_list:
        for samples in samples_list:
            qrma = qrma_qubit_cost(channels, samples, amplitude_bits)["total_qubits"]
            parallel = frqa_multichannel_cost(channels, samples, amplitude_bits)
            results.append(
                {
                    "channels": channels,
                    "samples": samples,
                    "frqa_qubits": parallel,
                    "frqa_sequential_peak_qubits": amplitude_bits + required_bits(samples),
                    "qrma_qubits": qrma,
                    "saving_percent": round(100 * (parallel - qrma) / parallel, 2),
                }
            )
    return results
