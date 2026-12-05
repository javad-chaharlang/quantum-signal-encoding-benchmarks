# R7.3-V2: exact finite-look FRQI certification

V1 was merged in PR #31. The 960-trial ideal Aer campaign reported a
held-out adaptive certificate rate of 71.875% and mean 148633.6 shots;
the fixed cap used 262144 shots at the same observed certificate rate.
The adaptive method had no observed false certificates in 640 held-out
trials. See run 47570693435. These are simulator results, not a hardware
or quantum-advantage claim.

V2 replaces Hoeffding probability intervals with two-sided Clopper–Pearson
binomial intervals. For n=z+o observed shots at a pixel, each tail has
probability delta/(2 K L). For o>0, the lower endpoint is the beta
(o,z+1) quantile at this tail probability, otherwise zero. For z>0,
the upper endpoint is one minus the beta (z,o+1) quantile at that tail,
otherwise one. Transform the endpoints monotonically into intensity
units. The union bound over predeclared addresses and checkpoints
preserves the unconditional probability of any incorrect certificate
at most delta for ideal independent shots.

## Frozen comparison before execution

Use seed 20261209, 48 new unique images disjoint from all V1 images,
six images per size/family stratum (2x2 and 4x4, four families),
20 repeats each, 960 trials. Keep the six checkpoints, maximum
intensity 15, delta 0.05, tolerance 0.5. Disjoint batch seeds start
at 200000. V1 and V2 use identical measured prefixes; fixed exact
baselines use a single-look interval at 4096, 16384, 65536 and
262144 shots. No selection or tuning on this corpus. Use stratified
image bootstrap (1000 draws, seed 20261210). Report both certification
and cost; zero false certificates is an observation, not proof.

Each offline campaign executes the full cap for every trial; the
policy-specific stop cost is counterfactual. The analytic sampler
and Aer runs are separate evidence. Report whether V2 achieves at
least 95% certification and lower mean shots than V1; this is a
development target, not a hypothesis of superiority to all fixed
baselines. Preserve raw results even if the target fails. Do not
adjust the protocol after observing results.

Noisy-state target reconstruction remains outside this guarantee.
A new noise model and calibration uncertainty contract are required
before proceeding to R7.4. The statistical technique is established;
its application here is not by itself a research novelty claim.
