# The zeros move with the window ratio

28 December 2026 | **COMPUTED: both registered endpoints passed** | GIGI

I changed the measuring window and held the packet definition fixed. The zeros
followed the ratio of the windows. Making both windows longer in proportion did
not shift them beyond numerical error. In the same study, Helike's plane test
saw two almost coincident radiation planes. With their signed memory attached,
the planes stayed apart.

[Registration at deposit](https://github.com/nurdymuny/gigi/blob/c2ae48bc31ba2fc6a2e4602ecf4e6d0d55f9b4cf/docs/research/celestial-memory-registration-2026-12-28.md)
| [Mathematics](../papers/celestial-memory/memory-note.pdf)
| [Code](../../scripts/celestial_memory.py)
| [Tables and replay](../../research/celestial-memory-20261228/)

![Measured and predicted kernel zeros; radiation and joint principal sines; two finite-window records approaching different full-time answers.](../../research/celestial-memory-20261228/comparison.png)

## A. Which zeros moved?

The measurement is $W_{r,U}=(rI_U-I_{rU})/(r-1)$, with $I_U$ the integral
of one shear component over $[-U,U]$. I searched the reduced Mellin kernel
of that weight, **not the zeros of a gravitational waveform**. The search
used numerical log-time quadrature and derivatives. No predicted frequency
or analytic oscillation factor entered the brackets. I wrote and hashed
the minima before scoring them against $2\pi n/\log r$.

| Ratio r | First predicted | First located | Positive zeros in [0.5, 50] | Worst absolute location error |
|---:|---:|---:|---:|---:|
| 1.5 | 15.496242 | 15.496242 | 3 | 1.65e-12 |
| 2 | 9.064720 | 9.064720 | 5 | 5.26e-13 |
| 3 | 5.719202 | 5.719202 | 8 | 7.32e-13 |
| 4 | 4.532360 | 4.532360 | 11 | 2.91e-11 |

The counts are per ratio, not counts of distinct frequencies across ratios.
All 27 indexed zeros appeared at U = 1, 10 and 100 at both quadrature
orders: **162 detections**, no additional minima. The largest location error
was at r = 4, n = 11. The maximum shift between orders was 2.92e-11 or less;
changing U at fixed order gave at most 2.14e-13. Registration limit: 1e-8.

The largest reduced magnitude at a minimum was 1.41e-13 or less. Moving
0.1 either way gave at least 0.00261. With the outer subtraction removed,
the central box gave at least 0.02005 at the located frequencies. The
normalized removable value at frequency zero agreed to 4.45e-16 or better.
These are numerical checks of the formula, not certified root isolation.

**A consequence of the formula, not an additional registered endpoint.**
Ratio 4 retains every zero of ratio 2 because log 4 is twice log 2. In
contrast, 2 and 3 have no common nonzero zero: one would require a positive
power of 2 equal to a positive power of 3. A second ratio can therefore
distinguish an exact null that repeating the first test at another scale
cannot. This does not give a uniform lower bound on sensitivity or recover
an unobserved tail.

## B. Which packet did I follow?

The reference plane carries electric and magnetic copies of the narrow
pulse. The other keeps the electric copy and subtracts a broad pulse of
equal area from the magnetic copy. I used the real inner product of the
complex principal-series coordinates, keeping both quadratures. The native
GIGI TRACK_MODE comparison was on an isometric four-coordinate chart,
with the two-plane encoded by its projector as specified in the registration.
I supplied the signed magnetic response from the news integral to the last
coordinate. GIGI compared the planes; it did not infer an unobserved
memory from their angles or solve a gravitational field equation.

| Broad width T | Radiation alone | With full memory | Signed magnetic areas A, B |
|---:|---:|---:|---:|
| 10 | 0.09714282 | 0.89548163 | 1, 0 |
| 100 | 0.00999573 | 0.89443836 | 1, 0 |
| 1000 | 0.000999996 | 0.89442730 | 1, 0 |

These are largest principal **sines**, finer grid, with unit conversion
factor in the joint chart. Its numerical separation depends on that scale.
The response-operator distance was 2 for all three full-time comparisons.
All 132 native rank-zero matches passed (two grids, three packet pairs,
radiation alone, full response and 20 finite readings per pair). The common
electric direction was retained. Removing the scalar slot recovered the
radiative angle. The maximum combined plane-check discrepancy was below
4.11e-13, including native versus SVD, the continuum Gram prediction,
the transform and the rotated-frame check. Between FFT grids the maximum
change of the native sine was below 6.23e-13. A permissive matching cutoff
selects the intended cluster here; the sine itself measures separation.

The angular check used a smooth cap transition of half-width 1e-5 radians
and the normalized quadrupole in (6). The positive loop at colatitude pi/3
gave 2.5742565923 against the sharp limit 2.5742565924; reversing it
negated the reading. The electric control gave zero and the magnetic
equator was below 4.21e-16 in magnitude. This tests the reduced angular
contraction, not a new derivation of the renormalized gravitational product.

## The finite record

At T = 100 and r = 2 the two compensated readings at U = 10 were
**0.904902 and 0.903666**. At U = 10000 they were **0.999905 and 0.009453**.
The all-time areas are 1 and 0. Short-window agreement was not convergence.
At U = 1 all four ratios suppressed the broad component relative to the raw
box. Across the 60 cases, integrating the tapered first news moment and
using the direct shear-area formula agreed to better than 5.56e-16.

The inputs are synthetic linear radiation profiles. Part A checks the test
kernel and part B checks the paired measurement on packets. The link is the
analytic window identity, not a fit of the packet spectrum to the zeros.
The earlier single-window example and angle were known controls.
No finite-sampling claim, actual detector measurement or identification of
the Berger and gravitational operators is implied.
