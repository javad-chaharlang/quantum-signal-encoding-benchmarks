# Research Roadmap

This repository uses quantum audio and image representations as **validated foundations**, not as the final research destination.

The project is organized around three broad technical themes:

- **Quantum Audio & Imaging**
- **Quantum Information Processing**
- **Quantum Machine Learning**

> **Project rule:** do not continue implementing or benchmarking a representation after it has provided the evidence needed for downstream research.

## Laboratory completion cycle — current development status (2026-12-06)

The following development milestones have been merged, without changing the
v0.6.0 scientific release:

| Lab stage | Evidence status |
|---|---|
| Infrastructure and bilingual curriculum | Published foundational learning platform |
| Interactive laboratory and benchmark center | PR #26: six analytic browser models and 36 actual Aer workshop runs |
| Advanced signal processing | PR #27: bounded QFT and Haar amplitude-state baselines with independent reference and inverse checks |
| Quantum information hiding | PR #28: reference-assisted QRDS/NEQR embedding, public watermark decision, 72-run Aer protocol |
| Quantum for AI | PR #29: 32 grouped synthetic NEQR cover/stego pairs; fixed classical and ideal quantum kernel pilot |
| AI for Quantum | PR #29: 288 ideal Aer FRQI runs; grouped held-out budget selection pilot |
| Original research | In progress: [FRQI confidence-certified readout candidate](docs/research/frqi_certified_readout.md); no novelty or performance claim yet |

The educational demonstrations and small pilots do not close the corresponding
scientific phases below. The next research gate is independent implementation
validation, a fixed larger evaluation and a targeted novelty review. Do not
promote the candidate to a release or claim superiority before those gates pass.

## Research trajectory

**Validated audio/image representations → controlled signal processing and representation selection → information hiding and extraction → ML/QML-based analysis and steganalysis → AI for Quantum optimization**

The repository prioritizes critical understanding and transition to original research over exhaustive reproduction of every operation in representation papers.

---

## Phase 0 — Repository recovery and regression audit (core checks passed; extensions pending)

Baseline: main at `b922f8f34f4d33b8c757a3b548592c3399edca44` (2026-08-12). Starting tagged release: v0.3.0 (2026-08-11). Check GitHub Releases for the current tag. Historical CI has been superseded by fresh successful PR runs: #16 (185 tests, 85% coverage), #17 (196 tests, 87%), and QRMA #15 (217 tests, 87%, Python 3.12; Python 3.10/3.11 matrix also passed). See Actions runs 47551853266, 47552192008 and 47552678881.

- [x] Align README, roadmap, research direction, changelog and citation metadata.
- [x] Re-run foundation CI on Python 3.10/3.11/3.12; dependency versions and platform recorded in workflow logs.
- [x] Preserve the legacy power-of-two API, singleton semantics, results and existing examples; document differences from QRDA.
- [x] Harden sample, count, bit-width and shot validation; test zero counts and missing addresses. Preserve valid-input behavior.
- [x] Preserve QRDS paper-specific symmetric input range; design explicit opt-in invalid-outcome accounting for noisy measurements, retaining strict default behavior.
- [x] Add transpiler seed to shot APIs; distinguish exact complex-state fidelity from probability support in QRMA.
- [x] Optimize minimum-shot search by advancing the existing coverage recurrence once and add threshold regression tests.
- [x] Define common preparation, quantization, padding, resources and readout contracts; implement initial matched mono-audio/image comparison (PR #19). Broader multichannel and noise-model campaigns remain open.
- [x] Align runtime requirements and record release environment and evidence. Continue monitoring dependency and runner warnings.

Exit gate: fresh lint, formatting and full test matrix pass; targeted regressions pass and historical evidence is preserved. No new release or QRMA merge before validation.

## Phase 1 — Minimal validated quantum-audio foundations

### QRDA — completed baseline

QRDA is the first validated quantum-audio baseline in the repository.

Completed work already includes the state definition, amplitude/time registers, arbitrary-length encoding, signed/unsigned preprocessing, primary-paper reproduction, reconstruction, state fidelity, logical/transpiled circuit interpretation, representative resource scaling, shot sensitivity, controlled noise analysis, and reproducible figures.

### QRDA closure

No additional QRDA operations are required now.

Deferred unless a later information-hiding experiment specifically needs them:

- connection;
- mixing;
- DPCM compression;
- MBE / combined compression;
- further hardware-oriented experiments.

The QRDA baseline and its concise critical assessment are complete.

See `docs/audio/qrda_critical_assessment.md`.

### FRQA — minimal comparison baseline

FRQA is included only as the second audio foundation required to compare direct signed-amplitude handling with QRDA.

Required:

- [x] primary-paper grounding;
- [x] amplitude/time register definition;
- [x] two's-complement signed-amplitude definition;
- [x] minimal independent encoder;
- [x] inverse reconstruction;
- [x] one validated example;
- [x] state validation;
- [x] one readable logical-circuit figure;
- [x] concise QRDA/FRQA comparison;
- [x] local-modification and information-hiding assessment.

Not required unless downstream research needs them:

- exhaustive reproduction of FRQA signal operations;
- large resource-scaling campaigns;
- separate shot/noise benchmark suites;
- implementation of every operation from the original paper.

### QRDS — completed fixed-point comparison baseline

QRDS was added because it contributes a meaningfully different information model: signed **fixed-point fractional** amplitude semantics.

Completed:

- [x] primary-paper grounding;
- [x] signed fixed-point two's-complement definition;
- [x] paper-aligned representable-range validation;
- [x] minimal encoder and decoder;
- [x] exact-state validation;
- [x] shot-based reconstruction;
- [x] local fractional modification;
- [x] logical and transpiled resource characterization;
- [x] controlled FRQA/QRDS equivalence regression tests;
- [x] methodology and critical assessment.

Key validated interpretation:

`QRDS(x, f)` and `FRQA(2^f x)` can produce identical computational-basis preparation under controlled matching conditions, while QRDS contributes explicit fixed-point semantics and fractional bit-plane meaning.

No additional QRDS arithmetic is required unless downstream information-hiding experiments need it.

### QRMA-inspired independent multichannel baseline (PR #15)

The old incomplete prototype was replaced with controlled amplitude loading, independent full-state fidelity and Aer shot decoding. The Python 3.10–3.12 matrix passed at 7e423081d26a17a5caa976f020650aa04dac5ccc. A reversible local XOR operates on the prepared state. Matched FRQA comparison distinguishes sequential peak from parallel aggregate width. The paper abstract is verified; its full text and exact worked example remain unavailable.

QRMA is justified because it adds a distinct **channel register** and therefore explicit multichannel addressability.

Required:

- [ ] full primary-text grounding (abstract and DOI verified);
- [x] amplitude/channel/time register definition;
- [x] signed two's-complement amplitude definition;
- [x] minimal multichannel encoder;
- [x] inverse reconstruction;
- [ ] reproduce a primary-paper example (independent synthetic examples validated);
- [x] exact-state validation;
- [x] local `(channel, time)` modification assessment;
- [x] logical/transpiled resource characterization;
- [x] controlled comparison with FRQA to isolate channel-register overhead;
- [x] concise critical assessment.

Not required unless downstream work needs them:

- exhaustive reproduction of QRMA signal operations;
- large scaling campaigns;
- broad noise/hardware campaigns;
- implementation of every operation from the paper.

### CQRDS — planned multichannel fixed-point comparison

CQRDS is retained because it combines the multichannel register structure with signed fixed-point fractional amplitudes.

The focused question is whether explicit fractional bit planes in a multichannel representation provide a more useful embedding surface than QRMA's integer amplitude words.

Implementation should remain minimal and comparison-driven.

### PMQA — planned probability/angle multichannel comparison

PMQA is retained because it places amplitude information in an angle/probability mechanism rather than a multi-qubit basis-value word.

The focused question is how this changes qubit count, reconstruction/measurement requirements, local modification semantics, and information-hiding suitability.

### Audio stop rule

No audio representation is added merely for completeness.

An additional representation is implemented only when it contributes a distinct information model required for later research, such as:

- signed versus unsigned amplitude semantics;
- integer versus fixed-point precision;
- single-channel versus multichannel addressability;
- basis-value versus probability/angle information placement.

After QRMA is validated, prepare the audio suitability matrix and proceed to image foundations. CQRDS and PMQA are conditional extensions, not mandatory prerequisites; implement them only when a specific downstream experiment requires their distinct properties.


---

## Phase 2 — Minimal quantum-image foundations (independent baselines)

Only the image representations required for information hiding, steganalysis, and medical-imaging research are implemented.

### FRQI

- [x] primary bibliographic grounding and explicit mathematical definition;
- [x] minimal encoder and independent synthetic grayscale examples;
- [x] independent complex-state fidelity and conditional-intensity reconstruction;
- [x] logical circuit text generator (release evidence);
- [x] pixel-information location analysis;
- [x] reversible local rotation and inverse validation.

### NEQR

- [x] primary bibliographic grounding and explicit mathematical definition;
- [x] minimal encoder and independent synthetic grayscale examples;
- [x] exact ideal intensity recovery for observed addresses;
- [x] logical circuit text generator (release evidence);
- [x] pixel-addressability analysis;
- [x] reversible local XOR and inverse validation.

### Controlled initial comparison

PR #19 passed lint, formatting and full tests on Python 3.10/3.11/3.12
(275 tests and 88% coverage on 3.12). The v0.5.0 release gate generates
the actual 60-run matched report and validates the distributions. This
is a small simulator study; paper-specific protocol reproduction, broad
scaling and hardware validation remain open. No medical images are used.

### Image stop rule

FRQI and NEQR are sufficient as the initial image foundations. Other representations are added only when they provide a necessary capability that these two do not provide.

---

## Phase 3 — Controlled Signal Operations and Representation Suitability Analysis (minimal scope validated)

Validate address-controlled operations on already prepared states, including unaffected addresses and inverse operations; distinguish classical modification and state re-preparation. Implement transforms only if a downstream task requires them.

This phase is intentionally compact. Its purpose is selection, not another large benchmark campaign.

For each selected representation, record:

- information location;
- signed-data handling;
- sample/pixel addressability;
- local controlled modification;
- reversibility;
- extraction requirements;
- measurement dependence;
- circuit overhead;
- entangling-gate exposure;
- compatibility with information hiding;
- compatibility with quantum machine learning;
- likely value for steganalysis.

Main output:

- [x] concise representation-suitability matrix;
- [x] justified task-driven selection of downstream representations;
- [x] explicit rejection/deferment of representations that add no useful capability.
- [x] shared addressed XOR and exact word transposition for basis encodings;
- [x] range-preserving QRDS fractional toggle, including blocked-write behavior;
- [x] independent complete small-operator matrices, inverse and state fidelity, padding and shot recovery;
- [x] eight-case incremental resource comparison; release evidence generator.

PR #21 validated the initial benchmark and operations with 291 tests and 90% coverage on Python 3.12 and successful 3.10/3.11 CI. No security or device-performance claim is made. Select QRDS for fixed-point mono audio and NEQR for image bit-plane experiments; retain FRQA and FRQI as comparisons. The next phase must define receiver knowledge and eligibility, separately report payload and extraction, and evaluate distortion, noise and detectability. A blocked QRDS write is not payload capacity.

---

## Education track — Quantum Signal Lab (English / Persian)

- [x] Publish the initial bilingual site and validate six shared notebooks.
- [x] Redesign the visual system, with local Vazirmatn and RTL support.
- [x] Rename the existing repository to quantum-signal-lab; retain scientific history and release artifacts.
- [x] Validate the expanded curriculum and deploy at the new Pages path (PR #24; Pages run 47562556782).
- [x] Validate and publish two practical labs: periodic audio quantization/reconstruction and matched 4×4 grayscale FRQI/NEQR shot sweeps (CI and Pages run 47565145959).
- [ ] Validate and deploy a six-representation browser lab with analytic register mapping, angle/probability, exact occupancy recurrence and seeded sampling.
- [ ] Validate and deploy a benchmark center using the actual 36 Aer workshop runs.
- [ ] Add coherent transform demonstrations only with inverse and independent state checks.
- [ ] Add research-paper pages with verified references; clearly separate article summary from reproduced experiments.
- [ ] Extend API documentation and research-linked courses as evidence becomes available.

### University fundamentals curriculum

- Chapters 01–05: published bilingual lessons (32 independent Python examples and five executed chapter notebooks), Qubit and Interference Explorers, eight successful Chromium interaction checks across both languages and two viewport sizes.
- Chapter 06: published (7 additional examples, executed notebook and analytic Schmidt Explorer).
- Chapter 07: included in this development package (10 additional examples and analytic Gate Explorer); deployment remains gated by CI and Pages.
- Chapters 08–20: planned, with independent chapter PRs and bilingual validation.
- Automated notebook execution and browser interaction checks now gate each site build; full visual and scientific review remain separate final completion gates.

### Completion cycle — evidence gates

| Stage | Required evidence before completion |
|---|---|
| Educational foundations | Strict bilingual build, notebook execution, release links and responsive/browser review |
| Interactive laboratory | Model boundary tests, bilingual parity, deployment and browser interaction checks |
| Benchmark center | Raw measured outcomes, matched protocol, reported uncertainty and separate coverage/error |
| Advanced processing | Independent mathematical reference and unitary/inverse tests; resource counts |
| Information hiding | Explicit receiver knowledge, eligibility, payload/BER, distortion, reversible operations and controlled noise; no security claim |
| Quantum for AI / steganalysis | Group-safe datasets, matched classical baselines, independent held-out metrics and ablations |
| AI for Quantum | Held-out configuration selection against simple heuristics, accounting for data/training/runtime cost |
| Original research | Literature-grounded gap, preregistered hypothesis, independent evaluation and limitations |

Stages after validated baselines remain open until their gates pass; a teaching demonstration is not a scientific research release.

The teaching edition remains pinned to v0.6.0. Scientific milestones and releases are unchanged.

## Phase 4 — Quantum Information Hiding

This is the first major specialist research phase.

Scope:

- quantum steganography;
- quantum watermarking;
- secure quantum data embedding;
- reversible payload extraction;
- representation-aware embedding.

Core tasks:

- [ ] define cover, payload, stego, embedding, and extraction models;
- [x] select initial representation(s) from Phase 3 (QRDS and NEQR; FRQA and FRQI comparators);
- [ ] reproduce only a small number of relevant baselines;
- [ ] implement reproducible embedding/extraction pipelines;
- [ ] measure payload capacity and extraction fidelity;
- [ ] measure cover/stego distortion;
- [ ] measure incremental circuit overhead;
- [ ] evaluate controlled attacks/noise where meaningful;
- [ ] identify limitations motivating original methods.

---

## Phase 5 — Quantum Machine Learning for Security-Oriented Signal Analysis

QML is introduced only when it serves a concrete signal-security task.

Scope may include quantum feature extraction, quantum kernels, variational classifiers, and QCNN-style models where justified.

Principles:

- [ ] retain classical baselines;
- [ ] keep model complexity proportionate to data scale;
- [ ] separate simulation claims from hardware claims;
- [ ] use ablation and representation-dependence analysis where useful.

---

## Phase 6 — Quantum Steganalysis

This is a primary original-research direction.

- [ ] define cover-vs-stego threat models;
- [ ] build controlled cover/stego datasets;
- [ ] identify representation-sensitive observables/descriptors;
- [ ] establish classical and quantum-aware baselines;
- [ ] develop QML-based steganalysis experiments;
- [ ] evaluate accuracy, ROC-AUC, precision, recall, and calibration where appropriate;
- [ ] perform ablation studies;
- [ ] evaluate payload-size, representation, and noise sensitivity;
- [ ] develop original methods after strong baselines are established.

---

## Phase 7 — AI for Quantum optimization (planned)

Start only after validated task data and a measurable decision problem exist. Predict reconstruction or extraction quality, select configurations under resource and shot constraints, and optimize embedding parameters. Compare with simple heuristics or random search, including data-generation, training and execution cost. Agentic AI may orchestrate experiments later; it is not a prerequisite.

## Application track — Secure Quantum Medical Imaging

Medical imaging is treated as an application domain for the mature information-hiding and steganalysis framework.

- [ ] encode small controlled medical-image examples;
- [ ] preserve diagnostically relevant structure;
- [ ] evaluate integrity/provenance watermarking;
- [ ] evaluate secure information hiding and steganalysis;
- [ ] measure image fidelity and task-relevant degradation;
- [ ] evaluate controlled robustness;
- [ ] compare with appropriate classical baselines;
- [ ] separate simulated feasibility from real-hardware claims.

---

## Release targets

- **v0.2.1** — QRDA validated baseline ✅
- **v0.3.0** — Validated FRQA baseline ✅
- **main after v0.3.0** — QRDS validated fixed-point baseline ✅
- **v0.4.0** — Published 2026-12-05: audited QRDS + independently validated QRMA-inspired audio baseline; full primary-text reproduction remains open
- **v0.5.0** — Published 2026-12-05: FRQI + NEQR independent grayscale baselines and matched mono-audio/image comparisons
- **v0.6.0** — Controlled signal operations and task-driven cross-modal selection; publication gated by CI, packaging and evidence generation
- **v0.7.0** — Cross-modal representation suitability + information-hiding baselines
- **v0.8.0** — QML for security-oriented signal analysis
- **v0.9.0** — Quantum steganalysis framework
- **v1.0.0** — Secure quantum multimedia applications; AI for Quantum milestones depend on available evidence

Release numbers describe tagged repository milestones. Work merged into `main` after the latest tag is development state until a new release is explicitly created.

## What is explicitly not a goal

This repository is not intended to:

- implement every quantum audio or image representation;
- reproduce every operation in every representation paper;
- create large benchmark suites when concise validation is sufficient;
- treat representation engineering as the final research contribution;
- imply hardware feasibility from ideal simulation;
- claim quantum advantage without controlled evidence.

> **Central question:** Which quantum information representations and processing strategies provide the most defensible foundation for information hiding, quantum machine learning, steganalysis, and secure medical imaging?
