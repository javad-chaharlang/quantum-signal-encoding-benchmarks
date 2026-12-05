# Installation and execution

[نسخه فارسی این صفحه](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/fa/start/install/)


Use Python 3.10–3.12. Install the exact teaching release directly from GitHub Releases (not PyPI). No cloud account is required.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install "https://github.com/javad-chaharlang/quantum-signal-encoding-benchmarks/releases/download/v0.6.0/quantum_signal_encoding_benchmarks-0.6.0-py3-none-any.whl" matplotlib pylatexenc jupyter
python -c "import qseb; print(qseb.__version__)"
```

Expected version: 0.6.0. Open the Colab link in a chapter or download its notebook. The website is static; Python runs locally or in Colab. Internet access is needed for installing dependencies.

[Quantum fundamentals](fundamentals.md)
