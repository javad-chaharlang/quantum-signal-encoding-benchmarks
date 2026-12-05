# Interactive representation laboratory

[نسخه فارسی](https://javad-chaharlang.github.io/quantum-signal-lab/fa/interactive/)

This browser lab computes the analytic ideal model locally; it does not run Qiskit, simulate device noise or access hardware. No data are sent to a server. Select one sample or pixel in a uniform address box; the remaining values are unspecified. The Bloch sphere represents only the conditional FRQI color qubit at the chosen address, not the complete image state.

<div id="quantum-interactive"></div>

## Model

$$j=2^q a+w,\qquad P(a)=1/K.$$

In basis encoding, q is data width and w the encoded word. FRQI uses one color qubit, $\theta=\pi v/(2M)$ and $P(1|a)=\sin^2\theta$. Joint probabilities equal conditional probabilities divided by K.

Expected address coverage is $1-(1-1/K)^S$. Full-coverage probability uses the exact occupancy recurrence; these quantities differ. Seeded sampling draws from the analytic ideal model, not Aer. For actual circuit execution use the [audio workshop](../workshops/audio.md) and [image workshop](../workshops/image.md).

## Exercises

1. Choose QRDS, four bits, value −1.75, address 2. Verify the word and basis index.
2. Compare FRQI and NEQR for width four and intensity five. Distinguish qubit count from the readout budget needed for accurate estimates.
3. Change the seed and compare sampled coverage with expected coverage.

[Benchmark center](../research/center.md)
