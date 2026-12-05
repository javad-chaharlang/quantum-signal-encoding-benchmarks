# FRQI and NEQR: independent minimal grayscale baselines

References: Le, Dong and Hirota, QIP 10, 63–84 (2011),
https://doi.org/10.1007/s11128-010-0177-y; Zhang, Lu, Gao and Wang,
QIP 12, 2833–2860 (2013), https://doi.org/10.1007/s11128-013-0567-z.
Bibliographic records and representation definitions ground these implementations;
the examples are independent synthetic cases, not reproductions of paper figures.

For side L=2^n (L>=2), pixel address i=yL+x is encoded in 2n qubits.
The low-order register is the color word. With q grayscale bits and
M=2^q-1, FRQI uses one color qubit and theta_i=pi*v_i/(2M):

$$|I_F\rangle=L^{-1}\sum_i(\cos\theta_i|0\rangle+\sin\theta_i|1\rangle)|i\rangle.$$

NEQR uses q color qubits:

$$|I_N\rangle=L^{-1}\sum_i|v_i\rangle|i\rangle.$$

Loading uses address-controlled RY(2 theta_i) or controlled X gates.
For NEQR, ideal observed addresses yield exact intensity words; unobserved
addresses are not reconstructed. For FRQI, conditional frequency p_hat(1|i)
is converted to round(2M asin(sqrt(p_hat))/pi). Coverage alone is not
precision: FRQI needs repeated measurements per pixel. No general exact
finite-shot FRQI reconstruction is promised.

Address-local operations are controlled RY(delta) and XOR(mask), respectively.
The inverse is RY(-delta) or the same XOR; both act on the existing state.
FRQI intensity interpretation after editing requires theta in [0,pi/2].
These are not arbitrary unknown-state overwrites or security algorithms.

Scope: square power-of-two integer grayscale images, q=1..16 (statevector
and simulation are practical only for tiny circuits); no padding, medical
data, hardware runs, optimized paper-specific compression or speedup claims.
