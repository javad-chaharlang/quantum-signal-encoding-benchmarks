# Research candidate: confidence-certified FRQI reconstruction

Status: candidate methodology and initial validation, not a novelty or performance claim.
The v0.6.0 package release is unchanged.

## Motivation and related work

The earlier FRQI ridge pilot selects a budget from image descriptors, with an
uncalibrated score. This candidate instead uses only observed quantum readout
and reports a simultaneous error certificate or an explicit failure to certify.
Adaptive quantum estimation already exists (Shlosberg et al., Quantum 7, 906,
2023, https://doi.org/10.22331/q-2023-01-26-906). Existing work also analyzes
FRQI reconstruction on noisy devices
(https://doi.org/10.1007/s11128-023-03838-0) and compares encodings under
measurement budgets (https://doi.org/10.1103/z33f-l4jg). A targeted literature
review is still required; no priority or original-method claim is asserted.

## Mathematical contract

For K addresses, independently prepared copies of an ideal FRQI state are
measured in the computational basis. At address a, the color bit is
Bernoulli with p_a = sin^2(pi I_a / (2 M)), where M is maximum intensity.
Conditional on the observed number n_a of shots at that address at a fixed
total-shot checkpoint, the color-one count is binomial.

Predeclare L cumulative checkpoints, delta in (0, 1), and an intensity
tolerance epsilon. For n_a > 0, define

    h_a = sqrt(log(2 K L / delta) / (2 n_a))
    g(p) = (2 M / pi) asin(sqrt(p))
    C_a = [g(max(0, p_hat - h_a)), g(min(1, p_hat + h_a))]

Hoeffding's inequality conditional on n_a, followed by a union bound over
addresses and checkpoints, yields simultaneous coverage at least 1-delta.
The same event holds at the first qualifying checkpoint. The certificate
requires every address to be observed and the largest distance from g(p_hat)
to its interval endpoints to be no greater than epsilon. If no checkpoint
qualifies, return not certified, rather than a false success. This is a
familywise unconditional false-certificate bound, not a conditional
probability of correctness given that the procedure stops.

This is a finite-look baseline using established statistical machinery.
It is not a hardware error guarantee: under stationary noisy readout it can
bound the measured conditional probabilities, not their discrepancy from
the intended state. Drift or correlated shots violate assumptions. Neither
unknown target access nor classical image descriptors are required by the
certificate. Every shot requires a newly prepared copy.

## Next experimental gate (fixed before the campaign)

Use independent synthetic 2x2 and 4x4 four-bit images from uniform, smooth,
edge and near-extreme families; 24 images per size, 6 per family; independent
seed blocks, 20 per image. Predeclare cumulative shot checkpoints
256, 1024, 4096, 16384, 65536, 262144; delta=0.05; epsilon=0.5 grid units.
Accumulate disjoint batches and stop only at a qualifying checkpoint.
Compare the same-prefix maximum-budget certificate, fixed 4096 and 65536
shot certificates, and a validation-only selected fixed-budget baseline.
Compare success and shots jointly; do not score unqualified outputs as
certified, and do not claim superiority merely for consuming fewer shots.
Report certificate rate, false certificates / all trials, max error,
mean absolute error, actual preparation counts, circuit width/depth/CX,
end-to-end time, and grouped uncertainty across images. Account for all
shots at the cap when no certificate is returned. Include boundary and
noisy-model stress tests; the ideal guarantee does not transfer to noisy
target reconstruction. Reserve a new corpus for any future tuning.

### Campaign operational definitions (fixed before execution)

Use seed 20261207 for the image corpus and unique deterministic seed blocks
100000 + (group * 20 + repeat) * 6 + look for disjoint batches. Each of the
eight size/family strata contributes two validation and four held-out images
(320 and 640 trials respectively). Select the cheapest single-look fixed
budget with at least 95% validation certification, or use the cap. No
test outcomes select this baseline. Fixed-budget methods use their own
single-look Hoeffding bound; the matched cap also uses the same six-look
bound as the adaptive method. This explicitly accounts for the multiplicity
penalty paid by the adaptive method.

The offline evidence run measures all six batches for every trial, including
after a virtual early stop, so that all policies share exactly the same shot
prefixes. The actual total is 251,658,240 simulated preparations per full
campaign. Policy-specific shots are counterfactual costs, not the physical
number executed by this offline comparison. Record cumulative sampling times
and circuit preparation/transpilation setup time separately; these are
simulator costs, not online or hardware latency measurements. Grouped
stratified bootstrap intervals resample held-out images (1000 draws, seed
20261208), not individual repeated measurements. Zero false certificates
is not a proof of safety; a zero-event bootstrap interval is degenerate.
Report conditional error only with its coverage. Independent analytic
multinomial counts serve as a distribution-level check, never as Aer evidence.

Run:
```bash
python examples/benchmarks/generate_frqi_certificate_campaign.py --sampler aer --output-dir artifacts/frqi-certificate
```

The ideal campaign is separate from the noise-stress extension, which remains
an open gate. Neither this campaign nor the analytic reference constitutes a
hardware experiment.

The initial code tests exact binomial noncoverage at selected probabilities,
missing addresses, invalid checkpoints, interval widening across a larger
checkpoint family, and a separately constructed two-address Aer circuit.
These tests are not the larger preregistered campaign. A public draft protocol
must not be described as a registered study or peer-reviewed contribution.

Go/no-go: proceed only if the independent implementation and evidence
pass, an adequately matched baseline shows a useful trade-off, and the
literature review establishes a defensible research gap. Otherwise retain
the certificate as an educational baseline and redesign the research.
