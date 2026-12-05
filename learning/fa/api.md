# مرجع توابع و کد منبع

[English version of this page](https://javad-chaharlang.github.io/quantum-signal-lab/api/)


برای مشاهده امضا، پارامترها و قرارداد هر تابع، فایل منبع نسخه آموزشی را باز کنید.

| ماژول | API |
|---|---|
| [QRDA](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/qrda_encoding.py) | build_qrda_circuit, simulate_qrda_counts, reconstruct_qrda_signal |
| [FRQA](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/frqa_encoding.py) | build_frqa_circuit, simulate_frqa_counts, reconstruct_frqa_signal |
| [QRDS](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/qrds_encoding.py) | build_qrds_circuit, simulate_qrds_counts, reconstruct_qrds_signal |
| [QRMA](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/audio/qrma_encoding.py) | build_qrma_circuit, simulate_qrma_counts, reconstruct_qrma_signal |
| [Image](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/image/encoding.py) | build_frqi_circuit, build_neqr_circuit, reconstruct_image, apply_pixel_operation |
| [Processing](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/src/qseb/processing/word_operations.py) | apply_addressed_xor, apply_addressed_word_swap, apply_qrds_fractional_toggle |

## قرارداد مشترک API

| خانواده | ورودی | خروجی و محدودیت |
|---|---|---|
| build_*_circuit | داده کلاسیک و تنظیم رجیستر | مدار بدون اندازه‌گیری و مشخصات |
| simulate_*_counts | مدار، تعداد مثبت اندازه‌گیری، بذرها | شمارش خام رشته‌های بیتی |
| exact_*_probabilities | مدار و مشخصات متناظر | توزیع احتمال ایده‌آل |
| decode_*_counts | شمارش و مشخصات | فراوانی گروه‌بندی‌شده بر اساس آدرس |
| reconstruct_* | شمارش و مشخصات | داده کلاسیک؛ فقدان آدرس مؤثر خطا ایجاد می‌کند |
| apply_addressed_xor | مدار، مشخصات، آدرس و ماسک | مدار جدید؛ QRDS به محافظ نیاز دارد |
| apply_addressed_word_swap | مدار، مشخصات، آدرس و دو کلمه | جایگشت موضعی برگشت‌پذیر |
| apply_pixel_operation | مدار، مشخصات، سطر، ستون، عملگر | FRQI زاویه به رادیان؛ NEQR ماسک XOR |

QRDS ورودی دقیق روی شبکه را می‌پذیرد. بازخوانی سخت‌گیرانه کلمه ممنوع را رد می‌کند؛ بازخوانی تشخیصی خروجی نامعتبر را جداگانه گزارش می‌دهد. آدرس QRMA زوج کانال و زمان و NEQR زوج سطر و ستون است. بازسازی FRQI تخمین شدت است. برای امضای دقیق تابع به منبع پیوندشده مراجعه کنید.
