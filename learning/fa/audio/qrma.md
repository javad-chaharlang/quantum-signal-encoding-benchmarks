# نمایش صوت چندکاناله مبتنی بر QRMA

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/audio/qrma/)


مرجع علمی: Şahin and Yilmaz (2019), [DOI 10.1007/s11128-019-2317-3](https://doi.org/10.1007/s11128-019-2317-3).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۲ × ۴ نمونه</b></div>
<div><span>عرض مدار نمونه</span><b>۶ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>کانال + زمان</b></div>
</div>

## مدل ریاضی و رجیسترها

از q بیت دامنه علامت‌دار، b=max(1,ceil(log2 C)) بیت کانال و l=max(1,ceil(log2 T)) بیت زمان استفاده کنید. مقدار با کنترل مشترک کانال و زمان نوشته می‌شود؛ آدرس‌های اضافی مستطیلی صفر هستند. این مبنای مستقل است نه بازتولید کامل مقاله.

$$|\psi\rangle=2^{-(b+l)/2}\sum_{t=0}^{2^l-1}\sum_{c=0}^{2^b-1}|w_{c,t}\rangle|c\rangle|t\rangle.$$

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-encoding-benchmarks/blob/main/notebooks/learning/qrma.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/lessons/qrma/executed.ipynb){ .md-button }

```python
from qseb.audio import build_qrma_circuit, reconstruct_qrma_signal, simulate_qrma_counts

original = [[1, -2, 3, 0], [-1, 2, -3, 1]]
circuit, spec = build_qrma_circuit(original, amplitude_bits=3)
counts = simulate_qrma_counts(circuit, shots=4096, seed_simulator=42, seed_transpiler=42)
reconstructed = reconstruct_qrma_signal(counts, spec)
assert reconstructed == original
```

## مدار کوانتومی واقعی

<figure class="lab-figure" markdown>

![مدار منطقی تولیدشده با Qiskit برای همین مثال.](../assets/lessons/qrma/circuit.png)

<figcaption>مدار منطقی تولیدشده با Qiskit برای همین مثال.</figcaption>
</figure>

## اندازه‌گیری و بازسازی

<figure class="lab-figure" markdown>

![شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.](../assets/lessons/qrma/counts.png)

<figcaption>شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.](../assets/lessons/qrma/reconstruction.png)

<figcaption>مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.</figcaption>
</figure>

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## تحلیل و محدودیت‌ها

دو کانال، چهار نمونه در هر کانال، شش کیوبیت. مقایسه با FRQA باید عرض بیشینه ترتیبی و مجموع عرض موازی را جدا کند. متن کامل مقاله در دسترس نبود.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-encoding-benchmarks/blob/v0.6.0/docs/audio/qrma_method.md).

## تمرین

آخرین نمونه هر کانال را حذف کنید؛ تعداد آدرس‌های اضافی و اثر آن بر پوشش را محاسبه کنید.
