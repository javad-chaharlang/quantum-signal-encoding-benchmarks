# Audio lab: sampling, quantization and FRQA

[نسخه فارسی](https://javad-chaharlang.github.io/quantum-signal-lab/fa/workshops/audio/)

[Run in Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/audio-workshop.ipynb){ .md-button .md-button--primary }
[Download executed notebook](../assets/workshops/audio/executed.ipynb){ .md-button }
[Raw report and counts](../assets/workshops/audio/report.json){ .md-button }

## Signal and experiment definition

One period of a synthetic 250 Hz sine at 8000 Hz contains 32 samples. This produces an audible synthetic signal, not recorded audio. Normalize the peak to 0.85, and quantize on the signed four-bit grid with scale 7.

$$t_i=i/8000,\quad x_i=0.85\sin(2\pi 250t_i),\quad w_i=\operatorname{round}(7x_i).$$

$$|\psi\rangle=\frac{1}{\sqrt{32}}\sum_{i=0}^{31}|w_i\bmod16\rangle|i\rangle.$$

Five address and four amplitude qubits give nine total. Separate quantization error $|x_i-w_i/7|$ from quantum reconstruction error $|w_i-\hat w_i|$ on the grid. Missing addresses are not imputed with zeros. In ideal sampling, each observed word is exact, but complete coverage is not guaranteed.

## Copyable baseline

```python
import numpy as np
from qseb.audio import build_frqa_circuit, simulate_frqa_counts, reconstruct_frqa_signal

t = np.arange(32) / 8000
x = 0.85 * np.sin(2 * np.pi * 250 * t)
words = np.rint(7 * x).astype(int).tolist()
circuit, spec = build_frqa_circuit(words, amplitude_bits=4)
counts = simulate_frqa_counts(circuit, shots=2048, seed_simulator=42, seed_transpiler=42)
recovered = reconstruct_frqa_signal(counts, spec)
assert recovered == words
print(np.mean(np.abs(x - np.asarray(recovered) / 7)))
```

[FRQA logical circuit](../assets/workshops/audio/FRQA_circuit.txt)


## Protocol and metrics

Four total budgets (32, 128, 512, 2048), three seeds (42, 52, 62), ideal Aer. Each measured circuit is transpiled once. Separate resource counts use rz/sx/x/cx, optimization 1 and transpiler seed 42. Every circuit is checked against an independent analytic reference state. O is the set of observed addresses.

$$C=\frac{N_{\mathrm{observed}}}{N},\qquad \mathrm{MAE}_{\mathrm{obs}}=\frac{\sum_{i\in O}|x_i-\hat x_i|}{|O|}.$$

$$P(\mathrm{all})=p_{S,N},\quad p_{s+1,j}=p_{s,j}\frac{j}{N}+p_{s,j-1}\frac{N-j+1}{N}.$$

The recurrence gives full-coverage probability for N uniform independent addresses (initial condition p_{0,0}=1). It differs from mean observed-address fraction; the plot labels them separately. Conditional MAE uses only observed addresses; exact recovery fraction uses all N addresses.

## Measured workshop results

<!-- WORKSHOP_RESULTS -->

<figure class="lab-figure" markdown>

![Coverage and error versus shot budget](../assets/workshops/audio/sweep.png)

<figcaption>Mean and sample standard deviation over three seeds; dashed curve is analytic full-coverage probability.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![Original and measured reconstruction](../assets/workshops/audio/comparison.png)

<figcaption>Final reconstruction at 2048 shots, seed 42.</figcaption>
</figure>

## Listen to the signal

One 32-sample period is repeated for one second at the original 8000 Hz sample rate. All three files share the same playback gain. Only one period is encoded and reconstructed; repeating it classically is not quantum processing of a full second of audio.

**Sampled reference**

<audio controls preload="none" src="../../assets/workshops/audio/reference.wav"></audio>

[WAV](../assets/workshops/audio/reference.wav)

**Quantized input**

<audio controls preload="none" src="../../assets/workshops/audio/quantized.wav"></audio>

[WAV](../assets/workshops/audio/quantized.wav)

**Quantum reconstruction**

<audio controls preload="none" src="../../assets/workshops/audio/reconstructed.wav"></audio>

[WAV](../assets/workshops/audio/reconstructed.wav)


## Exercises and interpretation

1. Change amplitude width to five and scale to 15; compare quantization error. 2. At 32 shots, distinguish complete coverage from conditional MAE. 3. Explain why 32 uniform addresses are not guaranteed to be covered in 32 draws.

Scope: small synthetic examples, no hardware or noisy-device validation. Three seeds illustrate finite-shot variation, not broad statistical inference.
