# نمایش صوت چندکاناله مبتنی بر QRMA

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/audio/qrma/)


مرجع علمی: Şahin and Yilmaz (2019), [DOI 10.1007/s11128-019-2317-3](https://doi.org/10.1007/s11128-019-2317-3).

<div class="lab-chapter">
<div><span>نمونه آموزشی</span><b>۲ × ۴ نمونه</b></div>
<div><span>عرض مدار نمونه</span><b>۶ کیوبیت</b></div>
<div><span>نوع نمایش</span><b>کانال + زمان</b></div>
</div>

## مدل ریاضی و رجیسترها

از q بیت دامنه علامت‌دار، b=max(1,ceil(log2 C)) بیت کانال و l=max(1,ceil(log2 T)) بیت زمان استفاده کنید. مقدار با کنترل مشترک کانال و زمان نوشته می‌شود؛ آدرس‌های اضافی مستطیلی صفر هستند. این مبنای مستقل است نه بازتولید کامل مقاله.

$$|\psi\rangle=2^{-(b+l)/2}\sum_{t=0}^{2^l-1}\sum_{c=0}^{2^b-1}|w_{c,t}\rangle|c\rangle|t\rangle.$$

## مثال تشریحی: آدرس‌دهی استریو

| کانال | t=0 | t=1 | t=2 | t=3 |
|---|---:|---:|---:|---:|
| 0 | 1 | -2 | 3 | 0 |
| 1 | -1 | 2 | -3 | 1 |

سه بیت دامنه، یک بیت کانال و دو بیت زمان در مجموع شش کیوبیت می‌سازند. ترتیب از کم‌ارزش به پرارزش در Qiskit دامنه، کانال و زمان است. در کانال ۱ و زمان ۲، آدرس مشترک 1+2×2=5 و کد منفی ۳ برابر 101 است. اندیس 5×8+5=45 و رشته اندازه‌گیری 101101 خواهد بود. هر هشت شاخه احتمال یک‌هشتم دارند. سیگنال دو در سه، شش آدرس مؤثر و دو آدرس اضافی دارد؛ بازخوانی را بر اساس آدرس مشترک انجام دهید.

**پاسخ تمرین:** حذف آخرین نمونه هر کانال دو آدرس اضافی ایجاد می‌کند. ماسک 100 در کانال ۱ و زمان ۲ مقدار منفی ۳ (101) را به مثبت یک (001) تبدیل می‌کند؛ تکرار آن مقدار اولیه را بازمی‌گرداند. شش کیوبیت QRMA را هم با پنج کیوبیت بیشینه اجرای ترتیبی FRQA و هم با ده کیوبیت مجموع اجرای موازی مقایسه کنید. پروتکل کامل مقاله QRMA بازتولید نشده است.

## پیاده‌سازی قابل اجرا

ابتدا بسته آموزشی را طبق راهنمای نصب آماده کنید. [راهنمای نصب](../start/install.md).

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/qrma.ipynb){ .md-button .md-button--primary }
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

## اعتبارسنجی مستقل و هزینه واقعی مدار

بردار حالت مرجع مستقیماً از روابط و داده کلاسیک، مستقل از تابع کدگذار، ساخته می‌شود. وفاداری حالت، فاصله تغییر کل بین توزیع ایده‌آل و تجربی، MAE، MSE، عمق مدار و تعداد CX از اجرای واقعی محاسبه می‌شوند.

<!-- LAB_METRICS -->

<figure class="lab-figure" markdown>

![مقایسه احتمال ایده‌آل و تجربی](../assets/lessons/qrma/probabilities.png)

<figcaption>احتمال نظری در کنار فراوانی نسبی مشاهدات؛ محور افقی رشته‌های بیتی است.</figcaption>
</figure>

[گزارش کامل JSON](../assets/lessons/qrma/validation.json){ .md-button }
[مدار تجزیه‌شده](../assets/lessons/qrma/transpiled_circuit.txt){ .md-button }

تنظیمات: شبیه‌ساز ایده‌آل، بذر ۴۲ برای شبیه‌ساز و Transpiler، سطح بهینه‌سازی ۱ و پایه rz/sx/x/cx بدون مدل اتصال سخت‌افزاری. وفاداری بالا تضمین دقت همه بازسازی‌های محدود یا امنیت نیست.

## شنیدن نمونه آموزشی

این فایل‌ها شنیداری‌سازی نمونه‌های کوچک هستند، نه فایل ضبط‌شده یا اثبات پردازش صوت در زمان واقعی. هر نمونه چهار بار نگه داشته می‌شود و الگوی حاصل به مدت یک ثانیه با نرخ ۸۰۰۰ هرتز تکرار می‌گردد؛ ضریب دامنه برای ورودی و خروجی یکسان است.

**ورودی**

<audio controls preload="none" src="../../assets/lessons/qrma/original.wav"></audio>

**بازسازی**

<audio controls preload="none" src="../../assets/lessons/qrma/reconstructed.wav"></audio>

[دریافت WAV ورودی](../assets/lessons/qrma/original.wav) · [دریافت WAV خروجی](../assets/lessons/qrma/reconstructed.wav)

## تحلیل و محدودیت‌ها

دو کانال، چهار نمونه در هر کانال، شش کیوبیت. مقایسه با FRQA باید عرض بیشینه ترتیبی و مجموع عرض موازی را جدا کند. متن کامل مقاله در دسترس نبود.

منابع و تحلیل تفصیلی: [مستند پژوهشی](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/audio/qrma_method.md).

## تمرین

آخرین نمونه هر کانال را حذف کنید؛ تعداد آدرس‌های اضافی و اثر آن بر پوشش را محاسبه کنید.
