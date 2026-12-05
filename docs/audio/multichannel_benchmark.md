# Multichannel resource comparison

The same signed integer samples, width, transpiler basis (rz, sx, x, cx),
optimization level 1 and seed 42 are used in QRMA and independent FRQA channel
circuits. Report raw size/depth, transpiled size/depth and CX counts per circuit.

Report both FRQA sequential peak width (reuse one register set) and parallel
aggregate width (one register set per channel). QRMA's smaller width relative to
the aggregate does not imply a lower peak width, fewer gates, faster execution,
lower measurement cost or quantum advantage. Padding and address-dependent
shot recovery must be included in downstream comparisons.

Run `python examples/audio/reproduce_multichannel_audio.py` for JSON metrics.
