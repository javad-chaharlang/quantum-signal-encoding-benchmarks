# R7.4.2 — adaptive budget feasibility protocol (implementation and analytic feasibility gate)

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

## Frozen V4 analytic feasibility campaign (before execution)

Seed 20261213: 12 new nonuniform images, two per side/family stratum,
excluding all V1/V2/V3 images. Development uses the first two V3 images
in each stratum, with fresh independent seeds. Four channels from V3;
five repetitions per image and channel, 240 development and 240 test
streams. Use the independent analytic channel sampler first; do not
call the resulting counts Aer evidence. An Aer confirmation is a separate
gate and is warranted only for a feasible candidate or a useful negative
control. All policies share disjoint prefix batches generated to the
largest per-stream look, for 1572864 actual simulated preparations per
stream. This is offline paired evaluation, not online physical cost.

At each cap, select one fixed triple of calibration-zero, calibration-one,
and target looks using development streams only: maximize certification
rate, then minimize total cost, then lexicographic tie-break. Fixed
certificates use single-look error allocation. Freeze selection before
held-out evaluation. Adaptive policies start at (4096,4096,256).
Balanced selects the stream with smallest current fraction of its
maximum, breaking ties by stream index. Width heuristic predicts next
counts by extrapolating observed frequencies (Jeffreys half-count
smoothing, deterministic largest-remainder integer allocation), then
chooses the greatest decrease in worst intensity radius per additional
preparation; break ties by cheapest increment then stream index.
Predicted counts are never used for the actual certificate. If the
current radius is unavailable use 15 for that address. No true channel
or image is passed into either policy. Stop on first certificate or when
no next look fits. Known-channel oracle at the largest affordable target
look, with a single-look interval, is a diagnostic only.

Report costs (including unused budget and normalized fraction), rate and
error separately per channel, with stratified image-group bootstrap
(1000 draws, seed 20261214). Report observed false certificates among
all trials, and coverage with conditional MAE. Retain all raw disjoint
batches, selected fixed allocations, adaptive paths and seeds. Classical
runtime and analytic sampling runtime are not hardware latency.
The 95% gate applies per noisy channel; compare adaptive with the fixed
allocation and balanced schedule at equal cap. No ML if the oracle
fails the 95% gate. A negative result is a valid feasibility outcome.

### فارسی — تثبیت کمپین V4

۱۲ تصویر مستقل جدید و ۱۲ تصویر توسعه از V3، چهار کانال و پنج تکرار
برای هر تصویر. انتخاب بودجه ثابت فقط روی توسعه انجام می‌شود. سیاست
تطبیقی تنها از شمارش‌های مشاهده‌شده استفاده می‌کند و پیش‌بینی شمارش
برای انتخاب شات، وارد گواهی نهایی نمی‌شود. ابتدا امکان‌پذیری آماری
بررسی می‌شود؛ نتایج این مرحله به‌عنوان اجرای Aer گزارش نمی‌شوند.


## Observed analytic feasibility outcome — 2026-12-06

Evidence: [run 47618958277](https://github.com/javad-chaharlang/quantum-signal-lab/actions/runs/47618958277),
head `b320e2dfe92dc1366d11556ed99618ca9256ebe8`,
[raw artifact 15975081071](https://github.com/javad-chaharlang/quantum-signal-lab/actions/runs/47618958277/artifacts/15975081071).
Downloaded ZIP SHA-256 verified against GitHub metadata:
`d90fbc98ce0fe89f69062594e4b1450ce3a4622832585c4291a59fe935125427`.
Independent structural audit: 480 streams, 7200 unique batch seeds,
valid batch totals, cap accounting, monotonic adaptive paths, summary
means and false-certificate flags. This is not an independent replay of
every certificate or an Aer V4 experiment.

Certification percentages (60 held-out trials per channel/cap):

| Cap | Channel (a,b) | Fixed | Balanced | Width | Oracle |
|---:|---|---:|---:|---:|---:|
| 393216 | 0,0 | 100 | 100 | 100 | 100 |
| 393216 | .01,.03 | 65 | 63.33 | 63.33 | 85 |
| 393216 | .02,.08 | 41.67 | 45 | 43.33 | 68.33 |
| 393216 | .05,.10 | 33.33 | 33.33 | 33.33 | 66.67 |
| 1572864 | 0,0 | 100 | 100 | 100 | 100 |
| 1572864 | .01,.03 | 90 | 86.67 | 86.67 | 98.33 |
| 1572864 | .02,.08 | 81.67 | 70 | 70 | 83.33 |
| 1572864 | .05,.10 | 70 | 58.33 | 58.33 | 80 |

At the largest cap and strongest noise, width uses mean 1005158
preparations versus balanced 1059840, but fixed achieves higher
certification (70% versus 58.33%). No observed false certificates for
deployable policies; oracle has two at the strongest channel and largest
cap (group 6, repeats 0 and 1, errors 0.52477 and 0.54170).
This is compatible with a nonzero error budget and must not be hidden.
The oracle is limited to the predeclared target grid, not a proof of
impossibility for arbitrary allocations or alternative estimators.
Offline sampling represents 754974720 preparations; not physical shots.

**NO-GO** for learned allocation under this protocol. Preserve the negative
result; do not increase caps or tune on the held-out set to rescue the
claim. The 95% gate fails even for the grid-limited oracle on two noisy
channels. No operational superiority or quantum advantage is established.
Ruff import-order correction is semantics-neutral; fresh CI and evidence
at the corrected head remain mandatory before merge.

### فارسی — نتیجه امکان‌سنجی

در سقف بزرگ، نرخ احراز دقت روش تطبیقی در سه کانال نویزی به‌ترتیب
۸۶٫۶۷، ۷۰ و ۵۸٫۳۳ درصد است. روش ثابت در شدیدترین نویز به ۷۰ درصد
می‌رسد و مرجع دارای اطلاعات کانال به ۸۰ درصد؛ مرجع در همین شرایط دو
تأیید اشتباه نیز دارد. کاهش هزینه نسبت به روش متوازن به معنای برتری
نسبت به خط مبنای ثابت نیست. بسته خام دانلود و هش آن کنترل شد؛ شمارش‌ها،
بذرها، هزینه و مسیرها و میانگین‌ها ممیزی شدند، اما بازاجرای مستقل
تمام گواهی‌ها هنوز انجام نشده است. رأی عدم ادامه یادگیری ماشین برای
این پروتکل ثابت است، نه اثبات ناممکن بودن همه روش‌های FRQI.
