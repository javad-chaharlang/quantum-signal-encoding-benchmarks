# شواهد پژوهشی و محدودیت‌ها

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/research/benchmarks/)


| نسخه | گزارش علمی |
|---|---|
| v0.4.0 | [اعتبارسنجی صوت](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.4.0/qrma_validation.json) |
| v0.5.0 | [مقایسه صوت و تصویر](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.5.0/matched_validation.json) |
| v0.6.0 | [ارزیابی پردازش](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.6.0/processing_validation.json) |

هزینه منابع با مجموعه گیت‌ها، سطح بهینه‌سازی و بذر مشخص گزارش می‌شود. وفاداری حالت، خطای بازسازی کلاسیک، پوشش آدرس و خروجی نامعتبر را جداگانه بررسی کنید. نویز مصنوعی جایگزین اعتبارسنجی سخت‌افزاری نیست. [پروتکل آزمایش](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/benchmark_protocol.md).

## تفسیر معیارهای تجربی

$$F=|\langle\psi_{\rm ref}|\psi\rangle|^2,\qquad D_{\rm TV}=\frac12\sum_j|p_j-\hat p_j|.$$

$$\operatorname{MAE}=\frac1L\sum_i|x_i-\hat x_i|,\quad
\operatorname{MSE}=\frac1L\sum_i(x_i-\hat x_i)^2.$$

$$\operatorname{PSNR}=10\log_{10}\frac{M^2}{\operatorname{MSE}},\qquad
\operatorname{SNR}=10\log_{10}\frac{\sum_i x_i^2}{\sum_i(x_i-\hat x_i)^2}.$$

M حداکثر شدت قابل نمایش تصویر است. خطای صفر PSNR بی‌نهایت و برای مرجع با انرژی غیرصفر SNR بی‌نهایت ایجاد می‌کند. وفاداری حالت خالص مستقل از خطای اندازه‌گیری است؛ TVD توزیع احتمال را مقایسه می‌کند نه همه اختلاف‌های فازی. واحد، پوشش آدرس و مخرج خطا را مشخص کنید. در صورت فقدان آدرس، پوشش و خطای شرطی باید جداگانه گزارش شوند.

آزمایش آرشیوی نسخه 0.5.0 دو بودجه ۱۲۸ و ۴۰۹۶، سه بذر، شبکه مشترک صوت تک‌کاناله، تصویر دو در دو یکسان و نویز مصنوعی/ایده‌آل دارد. هزینه آماده‌سازی، عملگر مستقل و افزایش هزینه مدار ترکیبی را جدا کنید. نسخه 0.6.0 هشت مثال قطعی پردازش دارد نه رتبه‌بندی آماری همه روش‌ها. نویز مصنوعی به معنی اعتبارسنجی سخت‌افزاری نیست. جدول‌های عددی و داده خام شش فصل از اجرای واقعی زمان ساخت تولید می‌شوند.

## آزمایش‌های عملی مقایسه‌ای

[صوت دوره‌ای](../workshops/audio.md) و [تصاویر خاکستری یکسان](../workshops/image.md) با چهار بودجه و سه بذر شبیه‌ساز بررسی می‌شوند. شمارش خام، منابع و بازسازی در فرایند ساخت تولید می‌شوند؛ این نتایج ادعای سخت‌افزاری یا برتری آماری عمومی نیستند.
