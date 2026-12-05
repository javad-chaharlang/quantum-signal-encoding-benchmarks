# مبانی کوانتوم برای نمایش سیگنال

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-encoding-benchmarks/start/fundamentals/)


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
