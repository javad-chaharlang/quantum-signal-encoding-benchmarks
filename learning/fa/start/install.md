# نصب و اجرای مثال‌ها

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/start/install/)


از Python 3.10 تا 3.12 استفاده کنید. نسخه آموزشی مشخص را مستقیماً از انتشار GitHub نصب کنید؛ این بسته در PyPI منتشر نشده است. حساب کوانتومی یا کلید API نیاز نیست.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install "https://github.com/javad-chaharlang/quantum-signal-encoding-benchmarks/releases/download/v0.6.0/quantum_signal_encoding_benchmarks-0.6.0-py3-none-any.whl" matplotlib pylatexenc jupyter
python -c "import qseb; print(qseb.__version__)"
```

نسخه مورد انتظار 0.6.0 است. پیوند Colab هر فصل یا فایل Notebook را باز کنید. سایت ایستا است و اجرای پایتون در محیط محلی یا Colab انجام می‌شود. نصب وابستگی‌ها به اینترنت نیاز دارد.

[مبانی کوانتوم](fundamentals.md)
