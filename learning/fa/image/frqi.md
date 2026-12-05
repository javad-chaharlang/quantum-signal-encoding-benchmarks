# FRQI — نمایش انعطاف‌پذیر تصاویر کوانتومی

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/image/frqi/)


مرجع علمی: Le, Dong and Hirota (2011), [DOI 10.1007/s11128-010-0177-y](https://doi.org/10.1007/s11128-010-0177-y).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۲ × ۲ پیکسل</b></div>
<div><span>عرض مدار نمونه</span><b>۳ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>زاویه</b></div>
</div>

## مدل ریاضی و رجیسترها

برای تصویر مربعی با ضلع L=2^n از 2n کیوبیت موقعیت و یک کیوبیت رنگ استفاده می‌شود. شدت q بیتی v با M=2^q−1 به زاویه θ تبدیل می‌شود. پس از برهم‌نهی آدرس‌ها، RY(2θ) کنترل‌شده اعمال می‌گردد. فراوانی شرطی شدت را تخمین می‌زند؛ پوشش آدرس به‌تنهایی تضمین دقت نیست.

$$\theta_i=\frac{\pi v_i}{2M},\quad |I_F\rangle=L^{-1}\sum_i(\cos\theta_i|0\rangle+\sin\theta_i|1\rangle)|i\rangle.$$
$$\hat v_i=\operatorname{round}\left(\frac{2M}{\pi}\arcsin\sqrt{\hat p(1|i)}\right).$$

## مثال تشریحی: شدت خاکستری تا چرخش

| آدرس | شدت | θ | زاویه RY | احتمال شرطی رنگ یک |
|:---:|---:|:---:|:---:|:---:|
| 00 | 0 | 0 | 0 | 0 |
| 01 | 85 | π/6 | π/3 | 1/4 |
| 10 | 170 | π/3 | 2π/3 | 3/4 |
| 11 | 255 | π/2 | π | 1 |

احتمال حاشیه‌ای موقعیت یک‌چهارم است؛ برای احتمال مشترک آن را در احتمال شرطی رنگ ضرب کنید. بنابراین در آدرس 01 احتمال مشترک رنگ صفر و یک به‌ترتیب سه‌شانزدهم و یک‌شانزدهم است. ابتدا H روی دو کیوبیت موقعیت و سپس RY کنترل‌شده برای زاویه‌های غیرصفر اعمال می‌شود. رشته 011 یعنی آدرس 01 و رنگ یک. اگر ۲۵ مشاهده از صد مشاهده همان آدرس یک باشد، تخمین معکوس ۸۵ است. خطای استاندارد فراوانی شرطی ریشه p(1−p)/n است که n تعداد مشاهدات همان آدرس، نه کل اندازه‌گیری‌ها است.

**پاسخ تمرین:** در آدرس 10 احتمال مشترک رنگ یک سه‌شانزدهم است. آماده‌سازی دقیق حالت تضمین بازسازی دقیق شدت از اندازه‌گیری محدود نیست. MAE را در چند بذر مقایسه و آدرس‌های مشاهده‌نشده را جداگانه ثبت کنید.

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/frqi.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/lessons/frqi/executed.ipynb){ .md-button }

```python
import numpy as np

from qseb.image import build_frqi_circuit, reconstruct_image, simulate_image_counts

original = [[0, 85], [170, 255]]
circuit, spec = build_frqi_circuit(original, intensity_bits=8)
counts = simulate_image_counts(circuit, shots=16384, seed_simulator=42, seed_transpiler=42)
reconstructed = reconstruct_image(counts, spec)
assert np.max(np.abs(np.asarray(original) - reconstructed)) <= 12
```

## مدار کوانتومی واقعی

<figure class="lab-figure" markdown>

![مدار منطقی تولیدشده با Qiskit برای همین مثال.](../assets/lessons/frqi/circuit.png)

<figcaption>مدار منطقی تولیدشده با Qiskit برای همین مثال.</figcaption>
</figure>

## اندازه‌گیری و بازسازی

<figure class="lab-figure" markdown>

![شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.](../assets/lessons/frqi/counts.png)

<figcaption>شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.](../assets/lessons/frqi/reconstruction.png)

<figcaption>مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.</figcaption>
</figure>

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## اعتبارسنجی مستقل و هزینه واقعی مدار

بردار حالت مرجع مستقیماً از روابط و داده کلاسیک، مستقل از تابع کدگذار، ساخته می‌شود. وفاداری حالت، فاصله تغییر کل بین توزیع ایده‌آل و تجربی، MAE، MSE، عمق مدار و تعداد CX از اجرای واقعی محاسبه می‌شوند.

<!-- LAB_METRICS -->

<figure class="lab-figure" markdown>

![مقایسه احتمال ایده‌آل و تجربی](../assets/lessons/frqi/probabilities.png)

<figcaption>احتمال نظری در کنار فراوانی نسبی مشاهدات؛ محور افقی رشته‌های بیتی است.</figcaption>
</figure>

[گزارش کامل JSON](../assets/lessons/frqi/validation.json){ .md-button }
[مدار تجزیه‌شده](../assets/lessons/frqi/transpiled_circuit.txt){ .md-button }

تنظیمات: شبیه‌ساز ایده‌آل، بذر ۴۲ برای شبیه‌ساز و Transpiler، سطح بهینه‌سازی ۱ و پایه rz/sx/x/cx بدون مدل اتصال سخت‌افزاری. وفاداری بالا تضمین دقت همه بازسازی‌های محدود یا امنیت نیست.

## تحلیل و محدودیت‌ها

برای تصویر ۲×۲ هشت‌بیتی سه کیوبیت کافی است. شرط کد صرفاً آزمون تلرانس برای این نمونه با بذر مشخص است، نه تضمین بازسازی دقیق. خطای شدت را در تعداد اندازه‌گیری کمتر بررسی کنید.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/image/frqi_neqr.md).

## تمرین

آزمایش را با ۱۲۸، ۱۰۲۴ و ۱۶۳۸۴ اندازه‌گیری اجرا کنید. MAE را در چند بذر مقایسه و پیکسل‌های مفقود را جدا ثبت کنید.
