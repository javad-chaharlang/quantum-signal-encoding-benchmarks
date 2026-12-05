# NEQR — نمایش بهبودیافته تصاویر کوانتومی

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/image/neqr/)


مرجع علمی: Zhang et al. (2013), [DOI 10.1007/s11128-013-0567-z](https://doi.org/10.1007/s11128-013-0567-z).

## مدل ریاضی و رجیسترها

برای تصویر مربعی با ضلع L=2^n از 2n کیوبیت موقعیت و q کیوبیت شدت استفاده می‌شود. آدرس سطری i=yL+x است. پس از H روی موقعیت، X کنترل‌شده بیت‌های یک شدت را می‌نویسد. در حالت ایده‌آل آدرس‌های مشاهده‌شده کلمه دقیق را برمی‌گردانند.

$$|I_N\rangle=L^{-1}\sum_{y=0}^{L-1}\sum_{x=0}^{L-1}|v_{y,x}\rangle|yL+x\rangle.$$

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-encoding-benchmarks/blob/main/notebooks/learning/neqr.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/lessons/neqr/executed.ipynb){ .md-button }

```python
from qseb.image import build_neqr_circuit, reconstruct_image, simulate_image_counts

original = [[0, 85], [170, 255]]
circuit, spec = build_neqr_circuit(original, intensity_bits=8)
counts = simulate_image_counts(circuit, shots=4096, seed_simulator=42, seed_transpiler=42)
reconstructed = reconstruct_image(counts, spec)
assert reconstructed == original
```

## مدار کوانتومی واقعی

![Qiskit circuit](../assets/lessons/neqr/circuit.png)

## اندازه‌گیری و بازسازی

![Measured counts](../assets/lessons/neqr/counts.png)

![Original and reconstructed signal](../assets/lessons/neqr/reconstruction.png)

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## تحلیل و محدودیت‌ها

برای همان تصویر ۲×۲ هشت‌بیتی ده کیوبیت لازم است. اندازه‌گیری محدود ممکن است آدرس‌ها را از دست بدهد و نویز کلمات را خراب کند. بازیابی کلمه پایه اثبات شتاب کلی نیست.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-encoding-benchmarks/blob/v0.6.0/docs/image/frqi_neqr.md).

## تمرین

با API پردازش همدوس بیت کم‌ارزش یک پیکسل را تغییر دهید و ثابت ماندن سایر کلمات را بررسی کنید.
