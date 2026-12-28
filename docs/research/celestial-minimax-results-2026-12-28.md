# Two windows are almost the best any reading can do

28 December 2026 | **COMPUTED:** E2 passed; E1, E3 and E4 failed (one bracket wider than registered, two predictions false) | GIGI

[Registration at deposit](https://github.com/nurdymuny/gigi/blob/c2cba6b21b7a1502d46cee15a68f189cbc3ac560/docs/research/celestial-minimax-registration-2026-12-28.md)
| [Sharpening note](celestial-memory-sharpening-2026-12-28.md)
| [Mathematics](../papers/celestial-memory/memory-note.pdf)
| [Code](../../scripts/celestial_minimax.py)
| [Receipts](../../research/celestial-minimax-20261228/)

**Erratum, 28 December 2026.** For the first moment at $p=3/2$, the
50-point check missed a tail excess between knots. At $U=759400000$ the
[archived packet](../../research/celestial-minimax-20261228/packet_n1_p1.5_m24.csv)
has $1.000019 < U^{3/2} \tau(U) < 1.000020$. Its score of 3.124487
is not a valid lower certificate. After rescaling, the certified lower
bound is **3.124427744**. The tables below preserve the historical
numerical scores. For all seven continuum bounds use
[Table 1 and Appendix B](../papers/celestial-memory/two-windows.pdf)
and the [outward-rounded record](../papers/celestial-memory/minimax-proof.txt).

I asked how much better than the compensated two-window reading any rule could do. Section 7 of the
note measures spin memory with error tolerance ε, under the tail class ∫_{|u|>U}|c| ≤ M U^{−p}. The
best worst-case error is C M^{1/(p+1)} ε^{p/(p+1)}, and the study computes C from both sides:
- an admissible worst-case packet gives a lower bound;
- an explicit window gives an upper bound.

**Spin memory.**
- At p = ½ and p = 1 the two bounds meet within 0.03%.
- At p = 2 and 3 they are 1.9% and 2.6% apart.
- The two-window reading at its best ratio is within 0.5%, 1.0%, at most 2.0% and at most 2.7% of the
  best possible rule.
- The ratio 2 used in the note is 39%, 23%, 11% and 8% above it.

**The first shear moment (the Δ = −1 target).**
- The plain odd window, with no subtraction, is within 1.1%, 0.8% and 2.0% of the best possible rule
  at p = 1.5, 2 and 3.

![Worst-case spin-memory packets, the best windows found and where the tail bound binds](../../research/celestial-minimax-20261228/minimax.png)

*Fine grid, spin memory, M = ε = 1. At p = 2 and 3 the window solver did not improve on its start,
which is the best two-box window; their window curves are that start.*

## The constants

**Spin memory (n = 0).** Fine grid; the gap is relative to the upper bound.

| p | lower bound | best window found | gap | best two-box (ratio r\*) | ratio 2 |
|---:|---:|---:|---:|---:|---:|
| 0.5 | 1.995057 | 1.995232 | 0.009% | 2.00466 (r\* = 15.0), +0.48% | 2.78219, +39.5% |
| 1 | 2.060961 | 2.061524 | 0.027% | 2.08185 (r\* = 7.74), +1.01% | 2.52605, +22.6% |
| 2 | 1.839415 | 1.875283 | 1.91% | 1.87532 (r\* = 4.55), at most +1.95% | 2.04789, at most +11.3% |
| 3 | 1.634244 | 1.678710 | 2.65% | 1.67871 (r\* = 3.57), at most +2.72% | 1.76126, at most +7.8% |

The two-box columns show each window's constant and how far it lies above the certified lower bound.
At p = 2 and 3 the true constant lies inside the bracket, so the excess is an upper limit.

**First shear moment (n = 1).** Fine grid.

| p | lower bound | best window found | gap | plain odd window |
|---:|---:|---:|---:|---:|
| 1.5 | 3.124487 (see erratum) | 3.159253 | 1.10% | 3.15929 |
| 2 | 2.032024 | 2.048352 | 0.80% | 2.04835 |
| 3 | 1.354917 | 1.381977 | 1.96% | 1.38198 |

For n = 1 the solver never improved on the plain odd window; that window is the best found in every cell.

## Endpoints

**E1, certificate: FAILED in one of seven cells.** Six cells meet both conditions: a fine-grid gap of
at most 2%, and each bound moving by at most 1% between grids. Spin memory at p = 3 has a gap of 2.65%,
so that cell reports its bracket [1.6342, 1.6787], not a constant. There the lower bound is stable
(0.21% between grids), and at both p = 2 and p = 3 the window solver did not improve on its best
two-box start. So the wide gap reflects the upper side.

**E2, prediction: PASSED.** At every p the certified lower bound for spin memory exceeds the midpoint
of the known controls: 1.9951, 2.0610, 1.8394 and 1.6342 against 1.4478, 1.4614, 1.3345 and 1.2249.
The compact semicircle packet was far from the worst case. The explicit two-window reading is close to
the best possible.

**E3, prediction: FAILED, and the failure is certified.** No window was found 5% below the plain odd
window. None can exist: that window is only 1.11%, 0.80% and 2.00% above the certified lower bound. The
plain odd window from the sharpening note is essentially optimal for the first shear moment, so its
shape needs no improvement.

**E4, prediction: FAILED.** I predicted the worst spin-memory packet would carry its memory in a slow
tail. It is compact.
- The tail bound binds only on a narrow band just outside the core: 2 to 5 fine nodes, for example
  U from 0.56 to 0.83 at p = ½ and from 1.47 to 1.62 at p = 3.
- The packets end near u = 6.2, 5.1, 3.8 and 3.2 for p = ½, 1, 2 and 3.
- At most 12% of the memory lies beyond u = 3, and none beyond u = 10.

The reason is that mass beyond a radius counts against the tail budget at every smaller radius. Moving
mass outward does not raise the cap; it only spends allowance where the bound already binds.

The picture I predicted does hold for the deeper target, which was not registered for E4. The
worst-case packets for the first shear moment carry 56%, 34% and 13% of their moment beyond u = 3 at
p = 1.5, 2 and 3, and at p = 1.5 they still carry 9.5% beyond u = 100. Its weight u rewards distant
mass, which is the three-lines statement that each step to the left costs one unit of tail decay.

**Positivity control: passed.** A signed first-moment packet (coarse grid, p = 2) reached the
nonnegative optimum to within 2e−13.

## What the best windows look like

At p = ½ and p = 1 the solver improved on the two-box window. The windows it found have three parts:
- a plateau W = 1, ending at u = 0.64 and u = 1.10;
- a compensating lobe at −0.074 and −0.155;
- a long negative tail falling like u^{−2}: −0.0145, −0.0015 and −0.00015 at u = 10, 30 and 100 for
  p = ½.

This is the shape optimal recovery predicts. At the saddle point the best window is π μ |D| c\*: π times
the norm multiplier times the half-derivative of the worst-case packet. A compactly supported c\*
makes that half-derivative fall like −1/u² outside its support. I have not computed the identity
directly; the computed windows are consistent with it.

At every optimum the noise term equals p times the bias term, as scaling requires. The windows found
give 0.490 at p = ½ and 0.969 at p = 1. The best two-box windows give exactly p.

## Gates and implementation history

- **G1 passed.** Both quadratic forms agree with direct frequency quadrature to 4e−12.
- **G2 passed.** The ramped two-box gives E = 2.79772, against 2 + K = 2.79762.
- **G3 failed as registered.** Piecewise-linear interpolation of the semicircle's square-root edge on
  the fixed grid moved its value by 0.2–3.8%. With 400 nodes clustered at the edge, the same code
  reproduces the control to about 1e−6.

The study ran three times, and every log is kept in
[solve.txt](../../research/celestial-minimax-20261228/solve.txt).
- **First execution.** It stopped with a NaN inside the trust-constr fallback.
- **Second execution.** It completed, but had two faults. The zero-mean correction of window starts
  shifted the plateau. Sparse tail sampling forced a rescaling of up to 4% for the first-moment packets.
- **Third execution.** It is the one scored here.

Deviations from the registered method, none of which changes how a bound is certified:
1. Packet tails were imposed at nodes and quarter points with their own bound U^{−p}, not the
   conservative u_{i+1}^{−p}. Admissibility still comes from the registered check on 50 points per cell
   and the final rescaling.
2. Windows were scored by their exact running-maximum bias, integrated in closed form on each cell.
3. Window solves fixed W to the target on [0, 0.05] and to zero beyond 200. The window grids gained the
   jump radii of the analytic controls (known before the study). Each solve kept the best of several
   starts, scoring every candidate exactly.

These are numerical certificates in floating point: the bias is integrated exactly, but the tail check
is sampled. They are not proofs. They are constants for a declared class of free packets, not detection
limits for any source, and compact binaries lie outside the class.

## What this changes in the note

The note's lower bound "matches the powers, not its constant". At p = ½ and 1 I now know the constant
to 0.03%. The remark should say that the note's ratio 2 is 8–40% above the best possible reading, and
that the best ratio comes within 0.5–2.7%.

The next step for p = 2 and 3 is to compute the window directly from the extremal packet by the
identity above and score it.

[Two Windows, One Curve](celestial-finite-sampling-2026-12-28.md) treats a different question: how
many finite reports recover the relative curve. The constants here concern the full moments.

## Replay

```text
python -I -B scripts/celestial_minimax.py gates OUT
python -I -B scripts/celestial_minimax.py solve OUT
python -I -B scripts/celestial_minimax_score.py
python -I -B scripts/celestial_minimax_plot.py
```

Python 3.11.15, NumPy 1.26.4, SciPy 1.10.1 and Matplotlib on macOS; about ten minutes in all. The
scorer and the plot read the archived receipts. The
[receipt README](../../research/celestial-minimax-20261228/README.md) lists the files and their digests.
