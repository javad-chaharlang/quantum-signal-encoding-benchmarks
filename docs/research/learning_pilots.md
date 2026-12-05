# Two exploratory learning pilots

These are intentionally bounded simulator studies, not new peer-reviewed methods or evidence of quantum advantage. The protocols, hyperparameters and group split are fixed before executing the reports.

## Quantum for AI / blind steganalysis

32 independently generated synthetic 4×4, three-bit NEQR cover groups. Each group yields one cover and one marked image using eight random selected addresses and eight random payload bits. The encoder and marked state are checked by exact NEQR state readout; the classifier sees only four classical descriptors, never the cover reference, payload, selected addresses, group identifier or change count. Twenty-four groups train, eight groups test. Unchanged marked pairs remain in the data. Standardize from training only. Compare fixed linear, RBF and four-qubit ideal fidelity kernels with identical ridge regularization 0.1, no test-set tuning. Report accuracy, balanced accuracy, ROC-AUC, predictions and resource counts. Exact state access is not a finite-shot or hardware implementation; the small synthetic group count cannot establish generalizable steganalysis performance.

## AI for Quantum / FRQI shot-budget selection

24 unique synthetic 2×2 four-bit images. Sixteen train, eight held out. Actual ideal Aer outcomes at 64/256/1024/4096 shots, seeds 42/52/62, giving 288 runs. Success is full address coverage and conditional MAE at most 0.5 intensity units. Fit a fixed ridge surrogate on training outcomes with image statistics and log shot budget, choose cheapest predicted score at least 0.8 or maximum budget as fallback. Compare pooled training pass-rate heuristic, fixed 1024 and maximum 4096. Report test-group choices, mean shots, empirical pass fraction and raw outcomes. Ridge scores are not calibrated probabilities. Training costs 192 simulation runs; the held-out evaluation uses 96. This is an offline decision pilot, not adaptive stopping, hardware validation or proof of superior selection.

## Interpretation gate

A positive or negative held-out result is informative. Do not select a favorable seed or tune on the held-out groups. Before stronger claims, define a larger independent corpus, device/noise protocols, repeated group splits and uncertainty, competing classical models, ablations and explicit cost accounting. Original research requires a literature-grounded novelty claim, not merely successful code execution.
