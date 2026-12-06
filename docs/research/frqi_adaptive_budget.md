# R7.4.2 — adaptive budget feasibility protocol (design only)

## Hypothesis and scope

V3 failed the 95% certification gate even with known-channel oracle at
262144 target preparations. Test whether a larger *common total budget*
and adaptive allocation improve certification without increasing false
certificates. No claim of quantum advantage. Stationary IID asymmetric
color readout only; ideal preparation and address readout.

## Simultaneous validity

Predeclare cumulative calibration looks per bit C=(4096,16384,65536,262144)
and target looks T=(256,1024,4096,16384,65536,262144,1048576).
Use independent infinite IID streams for each calibration bit and the
target, exposed only by prefix. Allocate delta=0.05: calibration tails
delta/(8 len(C)) for each of two bits and each look; target tails
delta/(4 K len(T)) for each address and look. Union bound covers all
prefixes, including adaptive selection of the next stream and stopping.
Do not reuse V3's single-look calibration intervals unchanged. Invert
the joint channel rectangle as in V3; fail closed for empty intervals,
unidentified channel or missing addresses. No assumption of independence
between stopping decisions and observed counts is required.

## Feasibility and comparison

First implement and independently test the simultaneous certificate,
including exact endpoint checks, unequal calibration budgets, missing
addresses and nonidentifiable channels. Before any new campaign, freeze
the policy, disjoint corpus and seeds in a subsequent commit. V3 is
development evidence only. Compare equal total caps of 393216 and
1572864 preparations (target plus both calibration streams); no
amortization. Include fixed allocations chosen on development data only,
a simple balanced schedule, a deterministic interval-width heuristic,
and known-channel oracle as a nondeployable diagnostic. Never use true
channel rates or ideal image values in a deployable policy. All policies
must use the same simultaneous error contract for adaptive looks; fixed
single-look baselines may use their tighter valid contract. Count
uncertified trials at actual cost, report unused budget and separately
report cap-normalized cost. Report per-channel certification, false
certification, MAE, maximum error, coverage, target and calibration
preparations, circuit width/depth/gates and classical runtime. Preserve
raw batches, decisions, seeds and group-level uncertainty. A policy
cannot exceed the cap, even when the next batch does not fit.

Gate: at each noisy channel require >=95% certification and no worse
observed false-certificate rate than the matched fixed baseline, plus
lower mean total cost at comparable certification, before claiming
operational superiority. Report uncertainty and negative findings;
zero observed errors does not establish zero risk. If even oracle fails,
report feasibility failure rather than adding ML. No training on the
held-out corpus. A learned policy is a separate conditional stage.

## فارسی

مرحله حاضر صرفاً طراحی پروتکل است. برای انتخاب تطبیقی تعداد شات‌های
کالیبراسیون باید بودجه خطا میان تمام نقاط توقف از پیش تعیین‌شده تقسیم
شود؛ استفاده مستقیم از تضمین تک‌مرحله‌ای V3 معتبر نیست. هزینه هر دو
حالت کالیبراسیون و اندازه‌گیری هدف در سقف مشترک منظور می‌شود. ابتدا
اعتبار ریاضی و آزمون مستقل، سپس تثبیت سیاست و مجموعه آزمون جدید انجام
می‌شود. در صورت شکست روش مرجع دارای اطلاعات کامل کانال، ورود به
یادگیری ماشین توجیه نشده است.
