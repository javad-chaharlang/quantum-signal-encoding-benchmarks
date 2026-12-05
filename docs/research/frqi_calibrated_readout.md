# R7.4: calibrated FRQI readout, first noise-model gate

Status: mathematical candidate and regression tests; not an evaluated
noise-resilient reconstruction result. This model isolates the color-bit
readout channel. It does not yet include address errors, circuit gate
errors, relaxation, calibration drift, correlated readout, or NEQR.

## Contract and guarantee

Let p be the ideal conditional color-one probability at an address.
The asymmetric color readout channel has error rates a=P(1|0) and
b=P(0|1). With ideal state preparation and perfect address measurement,
the measured probability is q=a(1-p)+(1-b)p.

Prepare known zero and one calibration states independently, estimate a
and b from their wrong-color counts, and retain two-sided exact binomial
intervals. Allocate delta/2 to these two intervals (each tail delta/8).
Allocate the remaining delta/2 to all K addresses and L fixed cumulative
target checkpoints (each tail delta/(4 K L)). On the joint coverage
event, the ideal target p satisfies

    q_lo <= a_hi + (1-b_lo-a_hi) p
    q_hi >= a_lo + (1-b_hi-a_lo) p

provided a_hi+b_hi<1. Hence intersect [0,1] with

    [(q_lo-a_hi)/(1-b_lo-a_hi),
     (q_hi-a_lo)/(1-b_hi-a_lo)].

An unidentified channel, missing address, or empty intersection does not
certify. Transform the endpoints to FRQI intensity via the monotone
inverse sine-square mapping. The calibrated plug-in estimate is clipped
to the feasible interval; certify only when the largest endpoint distance
for every address is at most epsilon. The union bound gives unconditional
false-certificate probability at most delta over all predeclared looks,
under the stated stationary IID channel model. It is not a guarantee under
unmodeled state-preparation or address errors.

## Next evaluation gate

Before evaluation, freeze a new disjoint image corpus and seeds; use
paired target batches for (i) naive ideal V2, (ii) plug-in correction
without calibration uncertainty, and (iii) calibrated certificate.
Include known-channel oracle as a diagnostic only, never a deployable
baseline. Use asymmetric error pairs (0,0), (0.01,0.03), (0.02,0.08)
and (0.05,0.10); choose fixed calibration shot budgets and charge them
in full to each image trial. Record calibration counts and target counts
separately. Evaluate actual Aer color-only readout with independent
calibration circuits; cross-check against an analytic channel sampler.
Report image-level false certificates against the ideal target,
certification rate, maximum error, MAE, target shots, calibration shots
and total preparation cost; group uncertainty by images. Report
out-of-model address noise and gate errors separately as stress tests,
without extending the mathematical guarantee to these conditions.

Calibration amortization across multiple images, NEQR word and address
readout, and gate-noise mitigation require separate protocols and are
not part of this first implementation. No original research claim is
made solely by applying established interval inversion.

## Fixed V3 pilot protocol (before results)

Use 24 unique nonuniform four-bit images, four per stratum (side 2 or 4;
smooth, edge, near-extreme); exclude every V1/V2 image, seed 20261211.
Five independently seeded trials per image at each of the four declared
color-only channels (480 target streams). Calibration per known bit:
4096 or 65536 shots, with common disjoint prefixes. Target checkpoints
remain 256, 1024, 4096, 16384, 65536, 262144. Delta 0.05, tolerance 0.5.
For each stream measure all target batches offline and compare the first
qualifying prefix for naive ideal V2, known-channel oracle, plug-in at
both calibration budgets, and calibrated certificates at both budgets.
Charge each calibrated or plug-in policy twice its per-bit calibration
budget, without amortization. The oracle has zero calibration cost only
as an unattainable diagnostic. Use independent calibration circuits
and seeds; use actual Aer color-only noise and an independent analytic
multinomial/binomial sampler. The first pilot excludes uniform images
because the four-bit uniform corpus has very few unused distinct cases.
Report per channel, not only pooled; stratified image-group bootstrap
(1000 draws, seed 20261212). Count failures at the cap in full.
Retain raw counts, seeds, resources and all non-certified outcomes.

Development gate: accept this model as a useful noise-aware baseline if
independent tests pass and it reports valid uncertainty under the assumed
channel; do not claim operational superiority unless the noisy conditions
show at least 95% certification and lower total preparation cost at
comparable reliability than a fixed-cap calibrated policy. Report failure
to reach this target, including calibration-limited extreme pixels.
There is no tuning on this corpus. Address/gate noise and drift remain
separate future stress tests. No hardware or novelty claim.
