# Research evidence and limitations

[نسخه فارسی این صفحه](https://javad-chaharlang.github.io/quantum-signal-lab/fa/research/benchmarks/)


| Release | Evidence |
|---|---|
| v0.4.0 | [Audio validation](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.4.0/qrma_validation.json) |
| v0.5.0 | [Matched audio/image report](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.5.0/matched_validation.json) |
| v0.6.0 | [Processing report](https://github.com/javad-chaharlang/quantum-signal-lab/releases/download/v0.6.0/processing_validation.json) |

Resource counts use a declared transpiler basis, optimization and seed. Separate state fidelity from classical reconstruction error and report address coverage and rejected observations. Synthetic noise is not device validation. The reports preserve original measurement counts where provided. See [benchmark protocol](https://github.com/javad-chaharlang/quantum-signal-lab/blob/v0.6.0/docs/benchmark_protocol.md).

## Interpreting experimental metrics

$$F=|\langle\psi_{\rm ref}|\psi\rangle|^2,\qquad D_{\rm TV}=\frac12\sum_j|p_j-\hat p_j|.$$

$$\operatorname{MAE}=\frac1L\sum_i|x_i-\hat x_i|,\quad
\operatorname{MSE}=\frac1L\sum_i(x_i-\hat x_i)^2.$$

$$\operatorname{PSNR}=10\log_{10}\frac{M^2}{\operatorname{MSE}},\qquad
\operatorname{SNR}=10\log_{10}\frac{\sum_i x_i^2}{\sum_i(x_i-\hat x_i)^2}.$$

M is maximum representable image intensity. Zero reconstruction error yields infinite PSNR, and infinite SNR for a nonzero reference. Pure-state fidelity is independent of shot error; TVD compares probability distributions rather than all phase differences. Report the physical units, coverage and error denominator. If addresses are missing, report coverage and conditional error separately.

The archived v0.5.0 experiment uses two shot budgets (128 and 4096), three seeds, common signed mono-audio grid, common 2×2 image and ideal/synthetic noise. Separate preparation, standalone operations and combined incremental costs. v0.6.0 has eight deterministic processing cases, not a statistical ranking of all methods. No hardware-calibrated result is implied by synthetic noise. The six chapters now provide measured local tables and raw data from the actual build.

## Practical comparison experiments

[Periodic audio](../workshops/audio.md) and [matched grayscale images](../workshops/image.md) use four shot budgets and three simulator seeds. Raw outcomes, resources and reconstruction evidence are generated in CI; no hardware or broad statistical superiority claim.
