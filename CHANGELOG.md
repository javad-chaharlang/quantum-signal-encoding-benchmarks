# Changelog

All notable changes to this project will be documented here.

## [0.4.0] - source milestone

- QRDS signed fixed-point baseline and controlled FRQA equivalence checks are present on main.
- Replace the incomplete QRMA prototype with a simulator-validated independent baseline (PR #15).
- Harden audio input/count validation and QRDS noisy-code accounting (PR #17).
- Optimize minimum-shot search and add threshold regression tests (PR #16).
- Align research documentation and release citation metadata.
- Add padding-aware uniform-address coverage calculations and a reproducible QRMA release-evidence generator.

## [0.3.0] - 2026-08-11

- Validated FRQA signed-integer baseline, exact-state and shot-based reconstruction, regression tests and circuit assets.

## [0.2.1] - 2026-08-07

- QRDA arbitrary-length encoding and primary-paper state/preparation validation.

## [0.1.0] - 2026-08-04

### Added

- Initial repository architecture
- Basis-encoded quantum audio implementation
- Exact statevector validation
- Aer shot-based simulation and decoding
- Reconstruction and circuit resource metrics
- Unit tests, notebook, documentation, and CI workflow
