<div align="center">

<img src="learning/en/assets/brand/lab-mark.svg" width="100" alt="Quantum Signal Lab">

# Quantum Signal Lab

**From classical signals to quantum intelligence**

Open bilingual university-level education and reproducible research in quantum audio, quantum imaging and signal processing.

[**English learning website**](https://javad-chaharlang.github.io/quantum-signal-lab/) · [**آزمایشگاه فارسی**](https://javad-chaharlang.github.io/quantum-signal-lab/fa/) · [فارسی — معرفی پروژه](README.fa.md)

[![CI](https://github.com/javad-chaharlang/quantum-signal-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/javad-chaharlang/quantum-signal-lab/actions/workflows/ci.yml) [![Learning site](https://github.com/javad-chaharlang/quantum-signal-lab/actions/workflows/learning-pages.yml/badge.svg)](https://github.com/javad-chaharlang/quantum-signal-lab/actions/workflows/learning-pages.yml) [![Release](https://img.shields.io/badge/scientific%20release-v0.6.0-087e83)](https://github.com/javad-chaharlang/quantum-signal-lab/releases/tag/v0.6.0) [![License](https://img.shields.io/badge/license-Apache--2.0-green)](LICENSE)

<img src="learning/en/assets/brand/signal-pipeline.svg" width="630" alt="Conceptual signal-to-measurement pipeline">

</div>

## Learn, implement, experiment

[Interactive browser laboratory](https://javad-chaharlang.github.io/quantum-signal-lab/interactive/) · [Quantum Benchmark Center](https://javad-chaharlang.github.io/quantum-signal-lab/research/center/)

Start with [installation](learning/en/start/install.md) and [quantum fundamentals](learning/en/start/fundamentals.md), then explore the six representation chapters. Every chapter has a mathematical model, register layout, worked example, copyable Python code, real Qiskit circuit, counts and reconstruction, limitations and exercises. Generated figures and executed notebooks are available on the learning website.

| Representation | Focus | English | فارسی | Notebook |
|---|---|---|---|---|
| QRDA | Unsigned audio | [Chapter](learning/en/audio/qrda.md) | [فصل](learning/fa/audio/qrda.md) | [Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/qrda.ipynb) |
| FRQA | Signed audio | [Chapter](learning/en/audio/frqa.md) | [فصل](learning/fa/audio/frqa.md) | [Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/frqa.ipynb) |
| QRDS | Fixed-point audio | [Chapter](learning/en/audio/qrds.md) | [فصل](learning/fa/audio/qrds.md) | [Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/qrds.ipynb) |
| QRMA-inspired | Multichannel audio | [Chapter](learning/en/audio/qrma.md) | [فصل](learning/fa/audio/qrma.md) | [Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/qrma.ipynb) |
| FRQI | Angle-encoded image | [Chapter](learning/en/image/frqi.md) | [فصل](learning/fa/image/frqi.md) | [Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/frqi.ipynb) |
| NEQR | Basis-encoded image | [Chapter](learning/en/image/neqr.md) | [فصل](learning/fa/image/neqr.md) | [Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/neqr.ipynb) |

Continue with [coherent operations](learning/en/processing/operations.md), [research benchmarks](learning/en/research/benchmarks.md) and the [API guide](learning/en/api.md).

## Hands-on laboratories

[Periodic audio and sampling](learning/en/workshops/audio.md) · [Matched FRQI/NEQR image comparison](learning/en/workshops/image.md) · [صوت](learning/fa/workshops/audio.md) · [تصویر](learning/fa/workshops/image.md)

Two additional reproducible notebooks sweep four shot budgets across three seeds; compare coverage and reconstruction separately, and download raw measured counts and generated figures.

## Run the scientific software

The validated package distribution retains its original name and import namespace for compatibility. Install the published release directly:

```bash
python -m pip install "https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.6.0/quantum_signal_encoding_benchmarks-0.6.0-py3-none-any.whl"
```

```python
from qseb.audio import build_frqa_circuit, simulate_frqa_counts, reconstruct_frqa_signal

circuit, spec = build_frqa_circuit([-3, -1, 0, 2, 3], amplitude_bits=3)
print(circuit.draw(output="text"))
print(reconstruct_frqa_signal(simulate_frqa_counts(circuit, shots=4096), spec))
```

## Research laboratory

- [Research software reference](docs/research_reference.md) — technical usage, experiments and validation.
- [Roadmap](ROADMAP.md) — representation and processing → information hiding → ML/QML → AI for Quantum.
- [Releases and machine-readable evidence](https://github.com/javad-chaharlang/quantum-signal-lab/releases) — preserved scientific milestones.
- [Contribution guide](CONTRIBUTING.md) · [Citation](CITATION.cff) · [License](LICENSE).

The existing scientific code, tests, results and releases remain in this repository. Small simulator examples establish functional correctness under declared conditions, not hardware performance, security or quantum advantage. QRMA-inspired is an independent baseline, not a full reproduction of the primary paper. Security and QML research remain planned stages.

Maintainer: Javad Chaharlang.
