# QRDS — نمایش کوانتومی سیگنال دیجیتال

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/audio/qrds/)


مرجع علمی: Li et al. (2018), [DOI 10.1007/s10773-018-3841-0](https://doi.org/10.1007/s10773-018-3841-0).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۶ نمونه</b></div>
<div><span>عرض مدار نمونه</span><b>۸ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>نقطه‌ثابت</b></div>
</div>

## مدل ریاضی و رجیسترها

با m بیت صحیح و f بیت کسری، عرض دامنه q=1+m+f است. نمونه‌ها باید روی شبکه دقیق باشند. قرارداد متقارن مقاله، منفی‌ترین کلمه مکمل دو را کنار می‌گذارد. آماده‌سازی با نوشتن کنترل‌شده کلمه صحیح مقیاس‌یافته است.

$$\Delta=2^{-f},\quad -2^m+\Delta\leq x_t\leq 2^m-\Delta.$$
$$w_t=(2^f x_t)\bmod 2^q,\qquad |X\rangle=2^{-k/2}\sum_{t=0}^{2^k-1}|w_t\rangle|t\rangle.$$

## مثال تشریحی: نقطه ثابت دودویی

برای m=2 و f=2 کلمه شامل پنج بیت از جمله علامت است. گام دامنه ۰٫۲۵ و بازه معتبر از منفی ۳٫۷۵ تا مثبت ۳٫۷۵ است؛ کلمه 10000 (منفی چهار) طبق قرارداد QRDS نامعتبر است.

| نمونه | عدد صحیح مقیاس‌یافته | کلمه |
|---:|---:|:---:|
| 2.25 | 9 | 01001 |
| 0.75 | 3 | 00011 |
| -1.25 | -5 | 11011 |
| 1.50 | 6 | 00110 |
| 2.50 | 10 | 01010 |
| -1.00 | -4 | 11100 |

دو کلمه اضافی صفرند. در آدرس ۲، اندیس برابر 2×32+27=91 و احتمال هر شاخه یک‌هشتم است. برای بازخوانی 11011 مقدار علامت‌دار منفی ۵ را بر چهار تقسیم کنید. تغییر کم‌ارزش‌ترین بیت کسری در 00110 مقدار 00111 یعنی ۱٫۷۵ را می‌دهد، اما برای 10001 کلمه نامعتبر 10000 تولید می‌کند. عملگر محافظت‌شده این جفت را ثابت نگه می‌دارد؛ تغییر مسدودشده ظرفیت مفید نیست.

**پاسخ تمرین:** منفی ۱٫۲۵ کلمه 11011 و کلمه ممنوع 10000 است. FRQA پنج‌بیتی مقیاس‌یافته همان کلمات پایه را دارد؛ معنای عددی نقطه ثابت به تنهایی اثبات کاهش هزینه نیست. [عملگرهای همدوس](../processing/operations.md).

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/qrds.ipynb){ .md-button .md-button--primary }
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

<figure class="lab-figure" markdown>

![مدار منطقی تولیدشده با Qiskit برای همین مثال.](../assets/lessons/qrds/circuit.png)

<figcaption>مدار منطقی تولیدشده با Qiskit برای همین مثال.</figcaption>
</figure>

## اندازه‌گیری و بازسازی

<figure class="lab-figure" markdown>

![شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.](../assets/lessons/qrds/counts.png)

<figcaption>شمارش خام خروجی‌های اندازه‌گیری؛ حداکثر ۱۲ خروجی پرتکرار.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.](../assets/lessons/qrds/reconstruction.png)

<figcaption>مقایسه ورودی و خروجی بازسازی‌شده از اندازه‌گیری.</figcaption>
</figure>

شکل‌ها و نتایج از اجرای واقعی Notebook در فرایند ساخت سایت تولید می‌شوند. محورهای نمودار و کدها در هر دو زبان یکسان هستند.

## اعتبارسنجی مستقل و هزینه واقعی مدار

بردار حالت مرجع مستقیماً از روابط و داده کلاسیک، مستقل از تابع کدگذار، ساخته می‌شود. وفاداری حالت، فاصله تغییر کل بین توزیع ایده‌آل و تجربی، MAE، MSE، عمق مدار و تعداد CX از اجرای واقعی محاسبه می‌شوند.

<!-- LAB_METRICS -->

<figure class="lab-figure" markdown>

![مقایسه احتمال ایده‌آل و تجربی](../assets/lessons/qrds/probabilities.png)

<figcaption>احتمال نظری در کنار فراوانی نسبی مشاهدات؛ محور افقی رشته‌های بیتی است.</figcaption>
</figure>

[گزارش کامل JSON](../assets/lessons/qrds/validation.json){ .md-button }
[مدار تجزیه‌شده](../assets/lessons/qrds/transpiled_circuit.txt){ .md-button }

تنظیمات: شبیه‌ساز ایده‌آل، بذر ۴۲ برای شبیه‌ساز و Transpiler، سطح بهینه‌سازی ۱ و پایه rz/sx/x/cx بدون مدل اتصال سخت‌افزاری. وفاداری بالا تضمین دقت همه بازسازی‌های محدود یا امنیت نیست.

## شنیدن نمونه آموزشی

این فایل‌ها شنیداری‌سازی نمونه‌های کوچک هستند، نه فایل ضبط‌شده یا اثبات پردازش صوت در زمان واقعی. هر نمونه چهار بار نگه داشته می‌شود و الگوی حاصل به مدت یک ثانیه با نرخ ۸۰۰۰ هرتز تکرار می‌گردد؛ ضریب دامنه برای ورودی و خروجی یکسان است.

**ورودی**

<audio controls preload="none" src="../../assets/lessons/qrds/original.wav"></audio>

**بازسازی**

<audio controls preload="none" src="../../assets/lessons/qrds/reconstructed.wav"></audio>

[دریافت WAV ورودی](../assets/lessons/qrds/original.wav) · [دریافت WAV خروجی](../assets/lessons/qrds/reconstructed.wav)

## تحلیل و محدودیت‌ها

شش نمونه، پنج کیوبیت دامنه و سه کیوبیت موقعیت؛ گام ۰٫۲۵. FRQA مقیاس‌یافته در عرض یکسان می‌تواند همان حالت پایه را بسازد. در حضور نویز، کلمه نامعتبر باید گزارش شود. تغییر بیت کسری به محافظ محدوده نیاز دارد.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/audio/qrds_method.md).

## تمرین

کلمه منفی ۱٫۲۵ و کلمه ممنوع را به دست آورید. هزینه XOR معمولی را با عملگر محافظت‌شده در فصل پردازش مقایسه کنید.
