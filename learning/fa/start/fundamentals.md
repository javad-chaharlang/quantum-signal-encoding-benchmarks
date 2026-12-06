# مبانی کوانتوم برای نمایش سیگنال

[مسیر جامع و فصل‌بندی‌شده مبانی کوانتوم](../fundamentals/index.md) — این صفحه مرور سریع قبلی است.

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/start/fundamentals/)


کیوبیت دارای دامنه‌های مختلط است و مربع قدر مطلق آنها احتمال اندازه‌گیری است. گیت‌های هادامارد برهم‌نهی یکنواخت آدرس‌ها را می‌سازند. اگر کلمه w با q بیت در کیوبیت‌های کم‌ارزش و آدرس a در کیوبیت‌های پرارزش قرار گیرد، اندیس پایه j خواهد بود.

$$|\psi\rangle=\alpha|0\rangle+\beta|1\rangle,\qquad |\alpha|^2+|\beta|^2=1.$$

$$H^{\otimes n}|0\rangle^{\otimes n}=2^{-n/2}\sum_{a=0}^{2^n-1}|a\rangle.$$

$$j=w+2^q a.$$

## اولین مدار

```python
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

circuit = QuantumCircuit(2)
circuit.h(1)
circuit.cx(1, 0)
print(circuit.draw(output="text"))
print(Statevector.from_instruction(circuit).probabilities_dict())
```

خروجی‌های 00 و 11 هر یک احتمال یک‌دوم دارند. در نمایش رشته بیتی Qiskit کیوبیت کم‌ارزش در سمت راست است. گیت X کنترل‌شده بیت داده را در آدرس انتخاب‌شده می‌نویسد؛ کنترل صفر با گیت‌های موقت X اجرا می‌شود. FRQI از چرخش RY کنترل‌شده استفاده می‌کند. در کدگذاری پایه، مقدار نمونه کلاسیک همان دامنه احتمال کوانتومی نیست.

**تمرین:** در مدار سه‌کیوبیتی ابتدا H را روی کیوبیت‌های ۱ و ۲ و سپس CX(1,0) اعمال کنید و چهار خروجی ممکن را پیش‌بینی کنید.

## گیت‌ها و هزینه بازخوانی

$$X=\begin{bmatrix}0&1\\1&0\end{bmatrix},\quad H=\frac1{\sqrt2}\begin{bmatrix}1&1\\1&-1\end{bmatrix}.$$

$$R_y(\theta)=\begin{bmatrix}\cos(\theta/2)&-\sin(\theta/2)\\\sin(\theta/2)&\cos(\theta/2)\end{bmatrix}.$$

$$E[M_{\mathrm{missing}}]=L(1-1/K)^S,\qquad S\geq K\ln(L/\delta).$$

هادامارد روی رجیستر آدرس، دامنه‌های احتمال برابر ایجاد می‌کند؛ سپس گیت‌های کنترل‌شده مقدار را در رجیستر داده می‌نویسند. این نمایش با کدگذاری مقادیر سیگنال به‌عنوان ضرایب حالت کوانتومی متفاوت است. برای L آدرس مؤثر در جعبه یکنواخت K آدرسی و S اندازه‌گیری مستقل، امید تعداد آدرس‌های مشاهده‌نشده از رابطه بالا محاسبه می‌شود. کران کافی تعداد اندازه‌گیری از نامساوی اجتماع با احتمال شکست پوشش حداکثر δ به دست می‌آید. این تضمین فقط پوشش است، نه بازیابی دقیق در نویز یا دقت تخمین FRQI.

**تمرین:** برای L=5، K=8 و δ=0.01، سقف 8 ln(500) برابر ۵۰ است. با نتیجه دقیق برنامه‌ریزی پویا مقایسه کنید.

```python
from qseb.benchmarks.address_coverage import minimum_address_shots

print(minimum_address_shots(5, 8, 0.99))
```
