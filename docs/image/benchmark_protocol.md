# Matched initial image and mono-audio comparison

The image case is a 2x2 eight-bit grayscale image [0,85;170,255].
The mono-audio case is [-3,0,3] on the common signed integer grid. QRDA
uses offset +4; FRQA uses the signed word; QRDS uses physical units x/2
with one integer and one fractional bit. Thus all three use three amplitude
bits and the same effective/padded address dimensions. QRMA's separate
multichannel comparison remains in the v0.4.0 evidence.

All cases use 128 and 4096 total shots, simulator seeds 42/52/62, a common
rz/sx/x/cx transpiler basis, optimization 1 and seed 42. Conditions are ideal
and synthetic CX depolarizing parameter 0.01 plus symmetric readout error
0.01 per qubit. No device calibration or routing is assumed.

Report logical and transpiled resources, effective coverage, exact fraction
over ALL effective addresses, conditional MAE/MSE on recovered addresses,
valid padding and invalid code fractions using original shot denominator.
Missing pixels are null, not zero. FRQI uses conditional probability estimation;
NEQR uses modal basis words. Do not equate exact address coverage with exact
FRQI intensity precision. QRDS invalid outcomes are counted, not remapped.

Run `python examples/image/generate_image_report.py --output-dir image-evidence`.
The release evidence includes independent complex state fidelity, readable
logical circuits, raw measurement counts, per-run metrics and mean/sample
standard deviation over seeds (conditional MAE omits runs with no coverage). This is a small controlled comparison,
not a general scaling or robustness ranking. Broader multichannel noise and
device-aware benchmarks are not closed by this experiment.
