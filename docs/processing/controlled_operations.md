# Controlled operations on prepared quantum signals

The phase-3 goal is a minimal, reversible processing substrate, not an
information-hiding protocol. For basis-word representations, let the state
be a superposition of encoded words w and addresses a.

## Addressed XOR

At a specified effective address a0, apply w -> w XOR m; elsewhere apply
identity. QRDA, FRQA, QRMA-inspired and NEQR support this operation.
Words are encoded bit patterns; a toggle is not necessarily arithmetic
addition, especially for signed sign bits. This is not arbitrary overwrite.

## Addressed word transposition

At a0 exchange two distinct encoded words u and v, fixing every other word.
A Gray path connects u and v by d=Hamming(u,v) single-bit edges. Swapping
adjacent words along the path and then back along all but the last edge
implements exactly the endpoint transposition, using 2d-1 fully controlled
flips (zero when d=0). Intermediate words, other addresses and phases are
restored. Applying the same operation twice is identity.

For QRDS the excluded most-negative word F=2^(q-1) must not be an endpoint.
A raw XOR can map a valid word into F and is therefore rejected by the
common QRDS API.

## Range-preserving QRDS fractional toggle

Let b be a fractional bit index. Addressed XOR by 2^b swaps pairs of
words, including the forbidden pair {F,F XOR 2^b}. Compose it with the
adjacent-word swap of exactly that pair. The net operation fixes both
members of the forbidden pair and toggles bit b for every other word.
It is a permutation on the entire computational basis and preserves
the valid QRDS subspace for arbitrary superpositions. The blocked valid
word does not toggle; an embedding protocol must account for this loss
of usable capacity and cannot silently treat blocked writes as successful.

## FRQI

Retain the existing addressed RY(delta) and inverse RY(-delta).
Its angle-to-intensity interpretation requires the resulting angle to stay
within [0,pi/2]. Rotation is not a basis-word operation.

## Validation and limits

Tests independently assemble complete basis permutation matrices for
small cases, check complex-state fidelity, padding, unaffected addresses,
inverses and actual shot reconstruction. The operation APIs require
the original named register layout and unmeasured circuit; callers are
responsible for supplying a unitary prepared circuit, not a noise channel.
No statevector or classical signal re-preparation is used by the operations.
No hardware, security, universal speedup or arbitrary overwrite claim.
