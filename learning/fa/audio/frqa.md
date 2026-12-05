# FRQA — نمایش انعطاف‌پذیر صوت کوانتومی

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/audio/frqa/)


مرجع علمی: Yan et al. (2018), [DOI 10.1016/j.tcs.2017.12.025](https://doi.org/10.1016/j.tcs.2017.12.025).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۵ نمونه</b></div>
<div><span>عرض مدار نمونه</span><b>۶ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>کلمات پایه</b></div>
</div>

## مدل ریاضی و رجیسترها

اعداد صحیح علامت‌دار با مکمل دو کدگذاری می‌شوند. محدوده q بیتی از −2^(q−1) تا 2^(q−1)−1 است. مثلاً منفی سه با سه بیت به 101 تبدیل می‌شود. آدرس‌های اضافه صفرند؛ آماده‌سازی با H و نوشتن کنترل‌شده انجام می‌گیرد.

$$w_t=x_t\bmod 2^q,\qquad |A\rangle=2^{-l/2}\sum_{t=0}^{2^l-1}|w_t\rangle|t\rangle.$$

## مثال تشریحی: مکمل دو

| دامنه علامت‌دار | کلمه | دامنه علامت‌دار | کلمه |
|---:|:---:|---:|:---:|
| -4 | 100 | 0 | 000 |
| -3 | 101 | 1 | 001 |
| -2 | 110 | 2 | 010 |
| -1 | 111 | 3 | 011 |

سیگنال آموزشی به کلمات 101، 111، 000، 010 و 011 به همراه سه کلمه 000 اضافی تبدیل می‌شود. شش کیوبیت داده، هشت حالت موجود ایجاد می‌کند. در زمان ۱، کد 111 اندیس 1×8+7=15 را می‌سازد. ابتدا سه H روی زمان و سپس تغییر بیت‌های یک با کنترل آدرس انجام می‌شود. اگر بیت پرارزش یک است، عدد بدون علامت w را منهای ۸ کنید؛ در غیر این صورت مقدار همان w است. پرتکرارترین مقدار علامت‌دار هر آدرس را انتخاب و آدرس اضافی را حذف کنید. آفست QRDA و مکمل دو FRQA الگوهای متفاوت دارند؛ عرض برابر تضمین هزینه یکسان نیست.

**پاسخ تمرین:** منفی چهار کد 100 و مثبت سه کد 011 دارد. تغییر بیت علامت 011، کلمه 111 یعنی منفی یک می‌دهد، نه مثبت چهار. مثال ۱۳ نمونه‌ای آرشیوی هفت کیوبیت و ۱۶ آدرس دارد.

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/frqa.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/lessons/frqa/executed.ipynb){ .md-button }

```python
from qseb.audio import build_frqa_circuit, reconstruct_frqa_signal, simulate_frqa_counts

original = [-3, -1, 0, 2, 3]
circuit, spec = build_frqa_circuit(original, amplitude_bits=3)
counts = simulate_frqa_counts(circuit, shots=4096, seed_simulator=42, seed_transpiler=42)
reconstructed = reconstruct_frqa_signal(counts, spec)
assert reconstructed == original
```

## مدار کوانتومی واقعی

<figure class="lab-figure" markdown>

![مدار منطقی تولیدشده با Qiskit برای همین مثال.](../assets/lessons/frqa/circuit.png)

<figcaption>مدار منطقی تولیدشده با Qiskit برای همین مثال.</figcaption>
</figure>

## اندازه‌گیری و بازسازی

<figure class="lab-figure" markdown>

![شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.](../assets/lessons/frqa/counts.png)

<figcaption>شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.](../assets/lessons/frqa/reconstruction.png)

<figcaption>مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.</figcaption>
</figure>

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## اعتبارسنجی مستقل و هزینه واقعی مدار

بردار حالت مرجع مستقیماً از روابط و داده کلاسیک، مستقل از تابع کدگذار، ساخته می‌شود. وفاداری حالت، فاصله تغییر کل بین توزیع ایده‌آل و تجربی، MAE، MSE، عمق مدار و تعداد CX از اجرای واقعی محاسبه می‌شوند.

<!-- LAB_METRICS -->

<figure class="lab-figure" markdown>

![مقایسه احتمال ایده‌آل و تجربی](../assets/lessons/frqa/probabilities.png)

<figcaption>احتمال نظری در کنار فراوانی نسبی مشاهدات؛ محور افقی رشته‌های بیتی است.</figcaption>
</figure>

[گزارش کامل JSON](../assets/lessons/frqa/validation.json){ .md-button }
[مدار تجزیه‌شده](../assets/lessons/frqa/transpiled_circuit.txt){ .md-button }

تنظیمات: شبیه‌ساز ایده‌آل، بذر ۴۲ برای شبیه‌ساز و Transpiler، سطح بهینه‌سازی ۱ و پایه rz/sx/x/cx بدون مدل اتصال سخت‌افزاری. وفاداری بالا تضمین دقت همه بازسازی‌های محدود یا امنیت نیست.

## شنیدن نمونه آموزشی

این فایل‌ها شنیداری‌سازی نمونه‌های کوچک هستند، نه فایل ضبط‌شده یا اثبات پردازش صوت در زمان واقعی. هر نمونه چهار بار نگه داشته می‌شود و الگوی حاصل به مدت یک ثانیه با نرخ ۸۰۰۰ هرتز تکرار می‌گردد؛ ضریب دامنه برای ورودی و خروجی یکسان است.

**ورودی**

<audio controls preload="none" src="../../assets/lessons/frqa/original.wav"></audio>

**بازسازی**

<audio controls preload="none" src="../../assets/lessons/frqa/reconstructed.wav"></audio>

[دریافت WAV ورودی](../assets/lessons/frqa/original.wav) · [دریافت WAV خروجی](../assets/lessons/frqa/reconstructed.wav)

## تحلیل و محدودیت‌ها

پنج نمونه، سه کیوبیت دامنه و سه کیوبیت زمان. تفسیر مستقیم علامت‌دار مفید است اما کاهش هزینه مدار نسبت به QRDA را تضمین نمی‌کند.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/audio/frqa_method.md).

## تمرین

کد سه‌بیتی منفی چهار و مثبت سه را بنویسید. توضیح دهید چرا تغییر بیت علامت معادل جمع معمولی نیست.
