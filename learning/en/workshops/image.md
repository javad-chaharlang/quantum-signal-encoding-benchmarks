# Image lab: matched FRQI and NEQR comparison

[نسخه فارسی](https://javad-chaharlang.github.io/quantum-signal-lab/fa/workshops/image/)

[Run in Colab](https://colab.research.google.com/github/javad-chaharlang/quantum-signal-lab/blob/main/notebooks/learning/image-workshop.ipynb){ .md-button .md-button--primary }
[Download executed notebook](../assets/workshops/image/executed.ipynb){ .md-button }
[Raw report and counts](../assets/workshops/image/report.json){ .md-button }

## Matched image and encodings

The synthetic 4×4 image uses a four-bit intensity grid from 0 to 15. Both methods receive the same image and total shot budget. Four position qubits plus one FRQI color qubit or four NEQR intensity qubits yield five and eight qubits.

$$|I_F\rangle=\frac14\sum_{i=0}^{15}(\cos\theta_i|0\rangle+\sin\theta_i|1\rangle)|i\rangle,\quad \theta_i=\frac{\pi v_i}{30}.$$

$$|I_N\rangle=\frac14\sum_{i=0}^{15}|v_i\rangle|i\rangle.$$

FRQI estimates intensities from conditional color-one frequency; NEQR uses the modal intensity word. A missing address is not a black pixel. Fewer FRQI data qubits do not imply lower total preparation and readout cost.

## Copyable baseline

```python
from qseb.image import (
    build_frqi_circuit,
    build_neqr_circuit,
    simulate_image_counts,
    reconstruct_image,
)

image = [[0, 3, 6, 9], [3, 6, 9, 12], [6, 9, 12, 15], [9, 12, 15, 0]]
for builder in (build_frqi_circuit, build_neqr_circuit):
    circuit, spec = builder(image, intensity_bits=4)
    counts = simulate_image_counts(circuit, shots=2048, seed_simulator=42, seed_transpiler=42)
    print(spec.method, reconstruct_image(counts, spec))
```

[FRQI logical circuit](../assets/workshops/image/FRQI_circuit.txt) · [NEQR logical circuit](../assets/workshops/image/NEQR_circuit.txt)


## Protocol and metrics

Four total budgets (32, 128, 512, 2048), three seeds (42, 52, 62), ideal Aer. Each measured circuit is transpiled once. Separate resource counts use rz/sx/x/cx, optimization 1 and transpiler seed 42. Every circuit is checked against an independent analytic reference state. O is the set of observed addresses.

$$C=\frac{N_{\mathrm{observed}}}{N},\qquad \mathrm{MAE}_{\mathrm{obs}}=\frac{\sum_{i\in O}|x_i-\hat x_i|}{|O|}.$$

$$P(\mathrm{all})=p_{S,N},\quad p_{s+1,j}=p_{s,j}\frac{j}{N}+p_{s,j-1}\frac{N-j+1}{N}.$$

The recurrence gives full-coverage probability for N uniform independent addresses (initial condition p_{0,0}=1). It differs from mean observed-address fraction; the plot labels them separately. Conditional MAE uses only observed addresses; exact recovery fraction uses all N addresses.

## Measured workshop results

<!-- WORKSHOP_RESULTS -->

<figure class="lab-figure" markdown>

![Coverage and error versus shot budget](../assets/workshops/image/sweep.png)

<figcaption>Mean and sample standard deviation over three seeds; dashed curve is analytic full-coverage probability.</figcaption>
</figure>

<figure class="lab-figure" markdown>

![Original and measured reconstruction](../assets/workshops/image/comparison.png)

<figcaption>Final reconstruction at 2048 shots, seed 42.</figcaption>
</figure>

## Exercises and interpretation

1. Change intensity width to three and rescale the image to 0–7. 2. Reduce the smallest budget to 16; report missing addresses separately. 3. Explain the differences between data width, CX cost and reconstruction accuracy for FRQI and NEQR.

Scope: small synthetic examples, no hardware or noisy-device validation. Three seeds illustrate finite-shot variation, not broad statistical inference.
