---
hide:
  - navigation
  - toc
---

<div class="lab-hero" markdown>

<div markdown>

<span class="lab-kicker">OPEN LEARNING & RESEARCH · QISKIT</span>

# Quantum Signal Lab

From mathematical signal representations to quantum circuits, measurement, reconstruction and reproducible research.

[Launch interactive lab](interactive/index.md){ .md-button .md-button--primary }
[Start learning](start/install.md){ .md-button }
[Explore GitHub](https://github.com/javad-chaharlang/quantum-signal-lab){ .md-button }

[نسخه فارسی](https://javad-chaharlang.github.io/quantum-signal-lab/fa/)

</div>

<div markdown>

![Conceptual signal-to-measurement pipeline](assets/brand/signal-pipeline.svg)

</div>

</div>

<div class="lab-stats">
<div class="lab-stat"><strong>6</strong><span>Audio & image representations</span></div>
<div class="lab-stat"><strong>8</strong><span>Executable notebooks</span></div>
<div class="lab-stat"><strong>2</strong><span>Learning languages</span></div>
<div class="lab-stat"><strong>v0.6.0</strong><span>Teaching software release</span></div>
</div>

## Explore the representations

Each chapter connects the mathematical model and register layout with runnable code, a real Qiskit circuit and measured reconstruction.

<div class="lab-grid" markdown>

<div class="lab-card" markdown>

![QRDA](assets/brand/qrda.svg)

<span class="lab-tag">AUDIO</span>

### QRDA

**Unsigned audio**

Offset, padding and binary sample loading.

[Open chapter](audio/qrda.md){ .lab-link }

</div>


<div class="lab-card" markdown>

![FRQA](assets/brand/frqa.svg)

<span class="lab-tag">AUDIO</span>

### FRQA

**Signed audio**

Two's-complement encoding and reconstruction.

[Open chapter](audio/frqa.md){ .lab-link }

</div>


<div class="lab-card" markdown>

![QRDS](assets/brand/qrds.svg)

<span class="lab-tag">AUDIO</span>

### QRDS

**Fixed-point audio**

Fractional precision and valid amplitude range.

[Open chapter](audio/qrds.md){ .lab-link }

</div>


<div class="lab-card" markdown>

![QRMA-inspired](assets/brand/qrma.svg)

<span class="lab-tag">AUDIO</span>

### QRMA-inspired

**Multichannel audio**

Joint channel/time addresses; independent baseline.

[Open chapter](audio/qrma.md){ .lab-link }

</div>


<div class="lab-card" markdown>

![FRQI](assets/brand/frqi.svg)

<span class="lab-tag">IMAGE</span>

### FRQI

**Angle-encoded images**

Controlled rotations and statistical readout.

[Open chapter](image/frqi.md){ .lab-link }

</div>


<div class="lab-card" markdown>

![NEQR](assets/brand/neqr.svg)

<span class="lab-tag">IMAGE</span>

### NEQR

**Basis-encoded images**

Pixel intensity words and exact ideal address readout.

[Open chapter](image/neqr.md){ .lab-link }

</div>

</div>

## A learning path from theory to research

<div class="lab-path" markdown>

<div class="lab-card" markdown>

<span class="lab-step">01 / LEARN</span>

### Build foundations

Qubits, gates, superposition and your first circuit.

[Quantum fundamentals](fundamentals/index.md)

6 of 20 chapters in this edition · [Qubit Explorer](fundamentals/qubit-explorer.md) · [Interference Explorer](fundamentals/interference-explorer.md) · [Schmidt Explorer](fundamentals/schmidt-explorer.md)

</div>

<div class="lab-card" markdown>

<span class="lab-step">02 / IMPLEMENT</span>

### Coherent processing

Reversible addressed edits on prepared signals.

[Processing operations](processing/operations.md)

</div>

<div class="lab-card" markdown>

<span class="lab-step">03 / RESEARCH</span>

### Evidence & reproducibility

Resource comparisons, reconstruction errors, limitations and next questions.

[Benchmark center](research/center.md) · [Research benchmarks](research/benchmarks.md) · [Roadmap](research/roadmap.md)

</div>

</div>

<div class="lab-note" markdown>

**Scientific scope** — Examples are small synthetic simulator experiments. Chapter figures are generated from actual notebooks; landing-page graphics are conceptual. No quantum-advantage or security claims are made.

</div>

Maintainer: Javad Chaharlang · [Scientific release](https://github.com/javad-chaharlang/quantum-signal-lab/releases/tag/v0.6.0) · [Source and citation](https://github.com/javad-chaharlang/quantum-signal-lab) · Apache-2.0

## Hands-on laboratories

<div class="lab-grid" markdown>

<div class="lab-card" markdown>

### Periodic audio lab

32 sampled points of a 250 Hz periodic sine; four-bit quantization, FRQA reconstruction, shot budgets and playable audio.

[Open audio lab](workshops/audio.md){ .lab-link }

</div>

<div class="lab-card" markdown>

### 4×4 image comparison

Matched four-bit grayscale input, two methods, four budgets and three seeds; pixel errors and address coverage.

[Open image lab](workshops/image.md){ .lab-link }

</div>

</div>
