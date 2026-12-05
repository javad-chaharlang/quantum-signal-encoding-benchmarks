# آزمایشگاه تصویر: مقایسه کنترل‌شده FRQI و NEQR

[نسخه انگلیسی](https://javad-chaharlang.github.io/quantum-signal-lab/workshops/image/)

[اجرا در Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/image-workshop.ipynb){ .md-button .md-button--primary }
[دریافت Notebook اجراشده](../assets/workshops/image/executed.ipynb){ .md-button }
[گزارش خام و شمارش‌ها](../assets/workshops/image/report.json){ .md-button }

## تعریف تصویر و دو روش

تصویر مصنوعی چهار در چهار، چهار بیتی و دارای شدت‌های صفر تا ۱۵ است. هر دو روش دقیقاً همین داده و بودجه کل اندازه‌گیری را دریافت می‌کنند. با چهار کیوبیت موقعیت، FRQI یک کیوبیت رنگ و NEQR چهار کیوبیت شدت دارد.

$$|I_F\rangle=\frac14\sum_{i=0}^{15}(\cos\theta_i|0\rangle+\sin\theta_i|1\rangle)|i\rangle,\quad \theta_i=\frac{\pi v_i}{30}.$$

$$|I_N\rangle=\frac14\sum_{i=0}^{15}|v_i\rangle|i\rangle.$$

در FRQI شدت از فراوانی شرطی رنگ یک تخمین زده می‌شود؛ در NEQR کلمه پرتکرار شدت استفاده می‌شود. در هر دو، آدرس مفقود به معنی پیکسل سیاه نیست. عرض کمتر FRQI به معنای هزینه کمتر کل آماده‌سازی و بازخوانی نیست.

## پیاده‌سازی پایه قابل کپی

```python
from qseb.image import (
    build_frqi_circuit,
    build_neqr_circuit,
    simulate_image_counts,
    reconstruct_image,
)

image = [[0, 3, 6, 9], [3, 6, 9, 12], [6, 9, 12, 15], [9, 12, 15, 0]]
for builder in (build_frqi_circuit, build_neqr_circuit):
    circuit, spec = builder(image, intensity_bits=4)
    counts = simulate_image_counts(circuit, shots=2048, seed_simulator=42, seed_transpiler=42)
    print(spec.method, reconstruct_image(counts, spec))
```

[FRQI مدار منطقی](../assets/workshops/image/FRQI_circuit.txt) · [NEQR مدار منطقی](../assets/workshops/image/NEQR_circuit.txt)


## پروتکل و معیارها

چهار بودجه ۳۲، ۱۲۸، ۵۱۲ و ۲۰۴۸ اندازه‌گیری؛ سه بذر ۴۲، ۵۲ و ۶۲؛ شبیه‌ساز ایده‌آل Aer. مدار اندازه‌گیری هر روش یک بار Transpile می‌شود. منابع مدار جداگانه با پایه rz/sx/x/cx، سطح بهینه‌سازی ۱ و بذر ۴۲ گزارش می‌شوند. وفاداری مرجع تحلیلی برای هر مدار بررسی می‌شود. O مجموعه آدرس‌های مشاهده‌شده است.

$$C=\frac{N_{\mathrm{observed}}}{N},\qquad \mathrm{MAE}_{\mathrm{obs}}=\frac{\sum_{i\in O}|x_i-\hat x_i|}{|O|}.$$

$$P(\mathrm{all})=p_{S,N},\quad p_{s+1,j}=p_{s,j}\frac{j}{N}+p_{s,j-1}\frac{N-j+1}{N}.$$

رابطه بازگشتی احتمال پوشش کامل را برای N آدرس یکنواخت و مستقل محاسبه می‌کند (شرط اولیه p_{0,0}=1). این احتمال با میانگین کسر آدرس‌های مشاهده‌شده یکی نیست؛ دو منحنی در نمودار با برچسب جدا نمایش داده می‌شوند. MAE شرطی فقط بر آدرس‌های مشاهده‌شده محاسبه می‌شود؛ کسر بازیابی دقیق با مخرج کل N گزارش می‌شود.

## نتایج واقعی اجرای آزمایش

<!-- WORKSHOP_RESULTS -->

<figure class="lab-figure" markdown>

![پوشش و خطا در بودجه‌های مختلف](../assets/workshops/image/sweep.png)

<figcaption>میانگین و انحراف معیار نمونه‌ای سه بذر؛ منحنی خط‌چین احتمال نظری پوشش کامل.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![ورودی و خروجی واقعی](../assets/workshops/image/comparison.png)

<figcaption>بازسازی نهایی با ۲۰۴۸ اندازه‌گیری و بذر ۴۲.</figcaption>
</figure>

## تمرین و تحلیل

۱. عرض شدت را به سه بیت و تصویر را به بازه صفر تا هفت تبدیل کنید. ۲. بودجه ۳۲ را به ۱۶ کاهش دهید؛ تعداد آدرس‌های مفقود را جدا گزارش کنید. ۳. تفاوت عرض مدار، تعداد CX و دقت بازسازی را برای FRQI و NEQR توضیح دهید.

محدودیت: نمونه کوچک و مصنوعی، نویز و سخت‌افزار واقعی آزموده نشده‌اند. سه بذر برای آموزش هستند، نه استنباط آماری فراگیر.
