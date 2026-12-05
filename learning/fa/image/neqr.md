# NEQR — نمایش بهبودیافته تصاویر کوانتومی

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/image/neqr/)


مرجع علمی: Zhang et al. (2013), [DOI 10.1007/s11128-013-0567-z](https://doi.org/10.1007/s11128-013-0567-z).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۲ × ۲ پیکسل</b></div>
<div><span>عرض مدار نمونه</span><b>۱۰ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>کلمات پایه</b></div>
</div>

## مدل ریاضی و رجیسترها

برای تصویر مربعی با ضلع L=2^n از 2n کیوبیت موقعیت و q کیوبیت شدت استفاده می‌شود. آدرس سطری i=yL+x است. پس از H روی موقعیت، X کنترل‌شده بیت‌های یک شدت را می‌نویسد. در حالت ایده‌آل آدرس‌های مشاهده‌شده کلمه دقیق را برمی‌گردانند.

$$|I_N\rangle=L^{-1}\sum_{y=0}^{L-1}\sum_{x=0}^{L-1}|v_{y,x}\rangle|yL+x\rangle.$$

## مثال تشریحی: آدرس پیکسل و کلمه شدت

| سطر، ستون | آدرس | شدت | کلمه دودویی | اندیس حالت |
|:---:|:---:|---:|:---:|---:|
| 0,0 | 00 | 0 | 00000000 | 0 |
| 0,1 | 01 | 85 | 01010101 | 341 |
| 1,0 | 10 | 170 | 10101010 | 682 |
| 1,1 | 11 | 255 | 11111111 | 1023 |

هشت کیوبیت رنگ و دو کیوبیت موقعیت، ده کیوبیت می‌سازند؛ دامنه احتمال هر شاخه یک‌دوم و احتمال یک‌چهارم است. اندیس برابر ۲۵۶ برابر آدرس به‌علاوه شدت است. در آدرس 01 چهار نوشتن X کنترل‌شده، در 11 هشت نوشتن و در پیکسل صفر هیچ نوشتن لازم نیست. مجموع نوشتن‌های منطقی ۱۶ است. رشته اندازه‌گیری را به دو بیت موقعیت و هشت بیت شدت تفکیک و پرتکرارترین کلمه هر آدرس را بازیابی کنید؛ آدرس مفقود به معنی پیکسل سیاه نیست. FRQI کیوبیت کمتر اما تخمین آماری می‌خواهد؛ هیچ‌کدام اثبات شتاب کلی نیست.

**پاسخ تمرین:** XOR با ماسک ۱ در سطر ۱ و ستون صفر، ۱۷۰ را به ۱۷۱ تبدیل می‌کند. بقیه پیکسل‌ها ثابت هستند و تکرار عملگر مقدار اولیه را بازمی‌گرداند.

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/neqr.ipynb){ .md-button .md-button--primary }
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

<figure class="lab-figure" markdown>

![مدار منطقی تولیدشده با Qiskit برای همین مثال.](../assets/lessons/neqr/circuit.png)

<figcaption>مدار منطقی تولیدشده با Qiskit برای همین مثال.</figcaption>
</figure>

## اندازه‌گیری و بازسازی

<figure class="lab-figure" markdown>

![شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.](../assets/lessons/neqr/counts.png)

<figcaption>شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.](../assets/lessons/neqr/reconstruction.png)

<figcaption>مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.</figcaption>
</figure>

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## اعتبارسنجی مستقل و هزینه واقعی مدار

بردار حالت مرجع مستقیماً از روابط و داده کلاسیک، مستقل از تابع کدگذار، ساخته می‌شود. وفاداری حالت، فاصله تغییر کل بین توزیع ایده‌آل و تجربی، MAE، MSE، عمق مدار و تعداد CX از اجرای واقعی محاسبه می‌شوند.

<!-- LAB_METRICS -->

<figure class="lab-figure" markdown>

![مقایسه احتمال ایده‌آل و تجربی](../assets/lessons/neqr/probabilities.png)

<figcaption>احتمال نظری در کنار فراوانی نسبی مشاهدات؛ محور افقی رشته‌های بیتی است.</figcaption>
</figure>

[گزارش کامل JSON](../assets/lessons/neqr/validation.json){ .md-button }
[مدار تجزیه‌شده](../assets/lessons/neqr/transpiled_circuit.txt){ .md-button }

تنظیمات: شبیه‌ساز ایده‌آل، بذر ۴۲ برای شبیه‌ساز و Transpiler، سطح بهینه‌سازی ۱ و پایه rz/sx/x/cx بدون مدل اتصال سخت‌افزاری. وفاداری بالا تضمین دقت همه بازسازی‌های محدود یا امنیت نیست.

## تحلیل و محدودیت‌ها

برای همان تصویر ۲×۲ هشت‌بیتی ده کیوبیت لازم است. اندازه‌گیری محدود ممکن است آدرس‌ها را از دست بدهد و نویز کلمات را خراب کند. بازیابی کلمه پایه اثبات شتاب کلی نیست.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/image/frqi_neqr.md).

## تمرین

با API پردازش همدوس بیت کم‌ارزش یک پیکسل را تغییر دهید و ثابت ماندن سایر کلمات را بررسی کنید.
