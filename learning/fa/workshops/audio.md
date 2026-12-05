# آزمایشگاه صوت: نمونه‌برداری، کوانتیزه‌سازی و FRQA

[نسخه انگلیسی](https://javad-chaharlang.github.io/quantum-signal-lab/workshops/audio/)

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/audio-workshop.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/workshops/audio/executed.ipynb){ .md-button }
[گزارش خام و شمارش‌ها](../assets/workshops/audio/report.json){ .md-button }

## تعریف مسئله و سیگنال

یک دوره سیگنال سینوسی مصنوعی ۲۵۰ هرتز با نرخ ۸۰۰۰ هرتز شامل ۳۲ نمونه است. این یک نمونه صوتی قابل شنیدن تولیدشده است، نه فایل ضبط‌شده. بازه نرمال‌شده دامنه با ضریب ۰٫۸۵ تعریف شده و کوانتیزه‌سازی به شبکه علامت‌دار چهار بیتی با ضریب ۷ انجام می‌شود.

$$t_i=i/8000,\quad x_i=0.85\sin(2\pi 250t_i),\quad w_i=\operatorname{round}(7x_i).$$

$$|\psi\rangle=\frac{1}{\sqrt{32}}\sum_{i=0}^{31}|w_i\bmod16\rangle|i\rangle.$$

پنج کیوبیت زمان و چهار کیوبیت دامنه (۹ کیوبیت) لازم است. خطای کوانتیزه‌سازی $|x_i-w_i/7|$ را از خطای بازسازی روی شبکه $|w_i-\hat w_i|$ جدا می‌کنیم. نمونه‌های مفقود صفرگذاری نمی‌شوند. با اندازه‌گیری ایده‌آل، کلمه هر آدرس مشاهده‌شده دقیق است؛ پوشش همه آدرس‌ها تضمین نمی‌شود.

## پیاده‌سازی پایه قابل کپی

```python
import numpy as np
from qseb.audio import build_frqa_circuit, simulate_frqa_counts, reconstruct_frqa_signal

t = np.arange(32) / 8000
x = 0.85 * np.sin(2 * np.pi * 250 * t)
words = np.rint(7 * x).astype(int).tolist()
circuit, spec = build_frqa_circuit(words, amplitude_bits=4)
counts = simulate_frqa_counts(circuit, shots=2048, seed_simulator=42, seed_transpiler=42)
recovered = reconstruct_frqa_signal(counts, spec)
assert recovered == words
print(np.mean(np.abs(x - np.asarray(recovered) / 7)))
```

[مدار منطقی FRQA](../assets/workshops/audio/FRQA_circuit.txt)


## پروتکل و معیارها

چهار بودجه ۳۲، ۱۲۸، ۵۱۲ و ۲۰۴۸ اندازه‌گیری؛ سه بذر ۴۲، ۵۲ و ۶۲؛ شبیه‌ساز ایده‌آل Aer. مدار اندازه‌گیری هر روش یک بار Transpile می‌شود. منابع مدار جداگانه با پایه rz/sx/x/cx، سطح بهینه‌سازی ۱ و بذر ۴۲ گزارش می‌شوند. وفاداری مرجع تحلیلی برای هر مدار بررسی می‌شود. O مجموعه آدرس‌های مشاهده‌شده است.

$$C=\frac{N_{\mathrm{observed}}}{N},\qquad \mathrm{MAE}_{\mathrm{obs}}=\frac{\sum_{i\in O}|x_i-\hat x_i|}{|O|}.$$

$$P(\mathrm{all})=p_{S,N},\quad p_{s+1,j}=p_{s,j}\frac{j}{N}+p_{s,j-1}\frac{N-j+1}{N}.$$

رابطه بازگشتی احتمال پوشش کامل را برای N آدرس یکنواخت و مستقل محاسبه می‌کند (شرط اولیه p_{0,0}=1). این احتمال با میانگین کسر آدرس‌های مشاهده‌شده یکی نیست؛ دو منحنی در نمودار با برچسب جدا نمایش داده می‌شوند. MAE شرطی فقط بر آدرس‌های مشاهده‌شده محاسبه می‌شود؛ کسر بازیابی دقیق با مخرج کل N گزارش می‌شود.

## نتایج واقعی اجرای آزمایش

<!-- WORKSHOP_RESULTS -->

<figure class="lab-figure" markdown>

![پوشش و خطا در بودجه‌های مختلف](../assets/workshops/audio/sweep.png)

<figcaption>میانگین و انحراف معیار نمونه‌ای سه بذر؛ منحنی خط‌چین احتمال نظری پوشش کامل.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![ورودی و خروجی واقعی](../assets/workshops/audio/comparison.png)

<figcaption>بازسازی نهایی با ۲۰۴۸ اندازه‌گیری و بذر ۴۲.</figcaption>
</figure>

## شنیدن سیگنال

یک دوره ۳۲ نمونه‌ای در نرخ اصلی ۸۰۰۰ هرتز به مدت یک ثانیه تکرار شده است. هر سه فایل ضریب پخش یکسان دارند. بازسازی فقط یک دوره را اندازه‌گیری و سپس به صورت کلاسیک تکرار می‌کند؛ پردازش یک ثانیه صوت روی سخت‌افزار کوانتومی نیست.

**مرجع نمونه‌برداری‌شده**

<audio controls preload="none" src="../../assets/workshops/audio/reference.wav"></audio>

[WAV](../assets/workshops/audio/reference.wav)

**ورودی کوانتیزه**

<audio controls preload="none" src="../../assets/workshops/audio/quantized.wav"></audio>

[WAV](../assets/workshops/audio/quantized.wav)

**بازسازی کوانتومی**

<audio controls preload="none" src="../../assets/workshops/audio/reconstructed.wav"></audio>

[WAV](../assets/workshops/audio/reconstructed.wav)


## تمرین و تحلیل

۱. عرض دامنه را به پنج بیت و مقیاس را به ۱۵ تغییر دهید؛ خطای کوانتیزه‌سازی را بررسی کنید. ۲. با ۳۲ اندازه‌گیری، پوشش کامل و MAE شرطی را از هم جدا کنید. ۳. اگر ۳۲ آدرس هر یک احتمال یک‌سی‌ودوم دارند، چرا ۳۲ اندازه‌گیری برای پوشش قطعی کافی نیست؟

محدودیت: نمونه کوچک و مصنوعی، نویز و سخت‌افزار واقعی آزموده نشده‌اند. سه بذر برای آموزش هستند، نه استنباط آماری فراگیر.
