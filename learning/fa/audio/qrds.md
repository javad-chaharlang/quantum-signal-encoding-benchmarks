# QRDS — نمایش کوانتومی سیگنال دیجیتال

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/audio/qrds/)


مرجع علمی: Li et al. (2018), [DOI 10.1007/s10773-018-3841-0](https://doi.org/10.1007/s10773-018-3841-0).

## مدل ریاضی و رجیسترها

با m بیت صحیح و f بیت کسری، عرض دامنه q=1+m+f است. نمونه‌ها باید روی شبکه دقیق باشند. قرارداد متقارن مقاله، منفی‌ترین کلمه مکمل دو را کنار می‌گذارد. آماده‌سازی با نوشتن کنترل‌شده کلمه صحیح مقیاس‌یافته است.

$$\Delta=2^{-f},\quad -2^m+\Delta\leq x_t\leq 2^m-\Delta.$$
$$w_t=(2^f x_t)\bmod 2^q,\qquad |X\rangle=2^{-k/2}\sum_{t=0}^{2^k-1}|w_t\rangle|t\rangle.$$

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-encoding-benchmarks/blob/main/notebooks/learning/qrds.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/lessons/qrds/executed.ipynb){ .md-button }

```python
from qseb.audio import build_qrds_circuit, reconstruct_qrds_signal, simulate_qrds_counts

original = [2.25, 0.75, -1.25, 1.5, 2.5, -1.0]
circuit, spec = build_qrds_circuit(original, integer_bits=2, fractional_bits=2)
counts = simulate_qrds_counts(circuit, shots=4096, seed_simulator=42, seed_transpiler=42)
reconstructed = reconstruct_qrds_signal(counts, spec)
assert reconstructed == original
```

## مدار کوانتومی واقعی

![Qiskit circuit](../assets/lessons/qrds/circuit.png)

## اندازه‌گیری و بازسازی

![Measured counts](../assets/lessons/qrds/counts.png)

![Original and reconstructed signal](../assets/lessons/qrds/reconstruction.png)

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## تحلیل و محدودیت‌ها

شش نمونه، پنج کیوبیت دامنه و سه کیوبیت موقعیت؛ گام ۰٫۲۵. FRQA مقیاس‌یافته در عرض یکسان می‌تواند همان حالت پایه را بسازد. در حضور نویز، کلمه نامعتبر باید گزارش شود. تغییر بیت کسری به محافظ محدوده نیاز دارد.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-encoding-benchmarks/blob/v0.6.0/docs/audio/qrds_method.md).

## تمرین

کلمه منفی ۱٫۲۵ و کلمه ممنوع را به دست آورید. هزینه XOR معمولی را با عملگر محافظت‌شده در فصل پردازش مقایسه کنید.
