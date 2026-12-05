# QRDA — نمایش کوانتومی صوت دیجیتال

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/audio/qrda/)


مرجع علمی: Wang (2016), [DOI 10.1007/s10773-015-2800-2](https://doi.org/10.1007/s10773-015-2800-2).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۵ نمونه</b></div>
<div><span>عرض مدار نمونه</span><b>۷ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>کلمات پایه</b></div>
</div>

## مدل ریاضی و رجیسترها

کلمه دامنه بدون علامت است؛ برای صوت علامت‌دار ابتدا آفست اضافه می‌شود. برای L نمونه، l=max(1,ceil(log2 L)) و m عرض رجیستر دامنه است. آدرس‌های اضافه کلمه صفر دارند، نه آفست صفر علامت‌دار. ابتدا H روی زمان و سپس X کنترل‌شده برای بیت‌های یک اعمال می‌شود.

$$S_t=x_t+2^{m-1},\qquad |B\rangle=2^{-l/2}\sum_{t=0}^{2^l-1}|S_t\rangle|t\rangle.$$

## مثال تشریحی: آفست علامت‌دار و آدرس

پنج نمونه با چهار بیت دامنه و آفست ۸ کدگذاری می‌شوند. سه بیت زمان، هشت آدرس شامل سه آدرس اضافی ایجاد می‌کند.

| زمان | ورودی | کلمه کدگذاری‌شده | اندیس بردار حالت |
|---:|---:|:---:|---:|
| 0 | -3 | 0101 | 5 |
| 1 | 0 | 1000 | 24 |
| 2 | 3 | 1011 | 43 |
| 3 | 5 | 1101 | 61 |
| 4 | 0 | 1000 | 72 |
| 5,6,7 | اضافی | 0000 | 80,96,112 |

احتمال هر حالت پایه موجود یک‌هشتم است. در زمان ۲ با آدرس 010، سه بیت یک کلمه 1011 با X کنترل‌شده نوشته می‌شود. برای کنترل صفر، X موقت اعمال و پس از نوشتن بازگردانده می‌شود. رشته 0101011 به زمان ۲ و مقدار بدون علامت ۱۱ اشاره می‌کند؛ با کم کردن ۸، نمونه ۳ به دست می‌آید. صفر آدرس اضافی با صفر علامت‌دار یکسان نیست. مجموع نوشتن‌های منطقی بیت در این مثال ۱۰ است، نه تعداد CX تجزیه‌شده.

**پاسخ تمرین:** برای سه نمونه مؤثر، دو بیت زمان و یک آدرس اضافی لازم است؛ احتمال هر شاخه یک‌چهارم است. در مثال ۱۵ نمونه‌ای مقاله که در مخزن پژوهشی آرشیو شده، وفاداری حالت یک و تعداد نوشتن‌های منطقی ۳۳ است، نه تعداد CX فیزیکی.

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/qrda.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/lessons/qrda/executed.ipynb){ .md-button }

```python
from qseb.audio import (
    build_qrda_circuit,
    reconstruct_qrda_signal,
    signed_to_unsigned_samples,
    simulate_qrda_counts,
    unsigned_to_signed_samples,
)

original = [-3, 0, 3, 5, 0]
unsigned = signed_to_unsigned_samples(original, amplitude_bits=4)
circuit, spec = build_qrda_circuit(unsigned, amplitude_bits=4)
counts = simulate_qrda_counts(circuit, shots=4096, seed_simulator=42, seed_transpiler=42)
recovered = reconstruct_qrda_signal(counts, spec)
reconstructed = list(unsigned_to_signed_samples(recovered, amplitude_bits=4))
assert reconstructed == original
```

## مدار کوانتومی واقعی

<figure class="lab-figure" markdown>

![مدار منطقی تولیدشده با Qiskit برای همین مثال.](../assets/lessons/qrda/circuit.png)

<figcaption>مدار منطقی تولیدشده با Qiskit برای همین مثال.</figcaption>
</figure>

## اندازه‌گیری و بازسازی

<figure class="lab-figure" markdown>

![شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.](../assets/lessons/qrda/counts.png)

<figcaption>شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.](../assets/lessons/qrda/reconstruction.png)

<figcaption>مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.</figcaption>
</figure>

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## اعتبارسنجی مستقل و هزینه واقعی مدار

بردار حالت مرجع مستقیماً از روابط و داده کلاسیک، مستقل از تابع کدگذار، ساخته می‌شود. وفاداری حالت، فاصله تغییر کل بین توزیع ایده‌آل و تجربی، MAE، MSE، عمق مدار و تعداد CX از اجرای واقعی محاسبه می‌شوند.

<!-- LAB_METRICS -->

<figure class="lab-figure" markdown>

![مقایسه احتمال ایده‌آل و تجربی](../assets/lessons/qrda/probabilities.png)

<figcaption>احتمال نظری در کنار فراوانی نسبی مشاهدات؛ محور افقی رشته‌های بیتی است.</figcaption>
</figure>

[گزارش کامل JSON](../assets/lessons/qrda/validation.json){ .md-button }
[مدار تجزیه‌شده](../assets/lessons/qrda/transpiled_circuit.txt){ .md-button }

تنظیمات: شبیه‌ساز ایده‌آل، بذر ۴۲ برای شبیه‌ساز و Transpiler، سطح بهینه‌سازی ۱ و پایه rz/sx/x/cx بدون مدل اتصال سخت‌افزاری. وفاداری بالا تضمین دقت همه بازسازی‌های محدود یا امنیت نیست.

## شنیدن نمونه آموزشی

این فایل‌ها شنیداری‌سازی نمونه‌های کوچک هستند، نه فایل ضبط‌شده یا اثبات پردازش صوت در زمان واقعی. هر نمونه چهار بار نگه داشته می‌شود و الگوی حاصل به مدت یک ثانیه با نرخ ۸۰۰۰ هرتز تکرار می‌گردد؛ ضریب دامنه برای ورودی و خروجی یکسان است.

**ورودی**

<audio controls preload="none" src="../../assets/lessons/qrda/original.wav"></audio>

**بازسازی**

<audio controls preload="none" src="../../assets/lessons/qrda/reconstructed.wav"></audio>

[دریافت WAV ورودی](../assets/lessons/qrda/original.wav) · [دریافت WAV خروجی](../assets/lessons/qrda/reconstructed.wav)

## تحلیل و محدودیت‌ها

پنج نمونه مؤثر، هشت آدرس، سه آدرس اضافه و هفت کیوبیت. آدرس اندازه‌گیری‌نشده با صفر جایگزین نمی‌شود. مثال مقاله اصلی در نتایج آرشیوی QRDA موجود است.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/audio/qrda_method.md).

## تمرین

طول سیگنال را از پنج به سه تغییر دهید؛ تعداد آدرس‌های اضافی و اندیس پایه هر نمونه را حساب کنید.
