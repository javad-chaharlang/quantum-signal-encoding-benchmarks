# عملگرهای همدوس و برگشت‌پذیر

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/processing/operations/)


XOR کنترل‌شده فقط در آدرس مؤثر انتخاب‌شده اعمال می‌شود و دو بار اجرای آن همانی است. جابه‌جایی دقیق دو کلمه با مسیر Gray و 2d−1 تغییر کنترل‌شده برای فاصله همینگ d>0 انجام می‌شود. در QRDS یک کلمه ممنوع است و عملگر محافظت‌شده جفت ممنوع را ثابت می‌گذارد. این عملیات بازنویسی دلخواه حالت ناشناخته نیست.

$$|w,a\rangle\mapsto |w\oplus m,a\rangle\quad(a=a_0).$$

```python
from qseb.audio import build_qrds_circuit, reconstruct_qrds_signal, simulate_qrds_counts
from qseb.processing import apply_qrds_fractional_toggle

circuit, spec = build_qrds_circuit([-0.75, 0.25, 0.5], integer_bits=0, fractional_bits=2)
edited = apply_qrds_fractional_toggle(circuit, spec, 1, 0)
print(reconstruct_qrds_signal(simulate_qrds_counts(edited), spec))
```

خروجی مورد انتظار [-0.75, 0, 0.5] است. اگر بیت صفر نمونه اول تغییر داده شود، عملگر آن را مسدود می‌کند. FRQI از RY موضعی و معکوس آن استفاده می‌کند و برای بازسازی شدت، زاویه نهایی باید در بازه معتبر بماند. [گزارش واقعی هشت آزمایش](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.6.0/processing_validation.json) و [تعریف ریاضی عملگرها](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/processing/controlled_operations.md).

**تمرین:** عملگر را دو بار اعمال و وفاداری حالت مختلط را مقایسه کنید.

## مدل عملگر برگشت‌پذیر

$$U_{a_0,m}=\sum_{a\ne a_0}I\otimes |a\rangle\langle a|+X_m\otimes |a_0\rangle\langle a_0|,\quad U_{a_0,m}^2=I.$$

در این رابطه X_m همان XOR با ماسک m است. مسیر Gray به شکل 001→011→111 و سپس بازگشت از یال نخست، دو سر مسیر را جابه‌جا و 011 را ثابت می‌کند. برای QRDS سه‌بیتی کلمه ممنوع 100 است؛ محافظ بیت صفر جفت {100,101} را ثابت نگه می‌دارد. محافظ ممکن است نوشتن معتبر را مسدود کند و همچنان گیت مصرف شود. FRQI با RY(δ) موضعی و سپس RY(−δ) حالت را بازیابی می‌کند. [معیارهای آزمایش](../research/benchmarks.md) و گزارش منتشرشده، هزینه مستقل و ترکیبی CX را تفکیک می‌کنند.
