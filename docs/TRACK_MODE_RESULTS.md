# TRACK_MODE worked example: the same plane, a new rank

**Question.** Is Helike still the same disturbance of the field once another
disturbance has a lower energy curvature? Reading only the two lowest
eigenvalues would confuse the answer. At the first field those slots hold
Helike. At the second they hold the rival.

## Published input

This is a replay of Davis's [By Enough, But Not Too Much, v1.1](https://www.davisgeometric.com/research/evidence/helike/2026-11-25/by-enough-v1.1.pdf),
not a physical measurement or a fabricated example matrix. The probe fetches
and hashes the original paper, its two public model files and its archived
crossing data at the pinned publication commit. Its only model call is the archived SU(2) Hessian and
gauge-map builder at j=0, t=3, y=1.5 and the indicated x. It passes the complete
upper triangle of the resulting 9 by 9 real H + G G^T form and the identity
Gram matrix to GIGI. The coframe and gauge axes are orthonormal at this fixed t.
No vector labels, eigenvalues or ordering hints enter the target bundle.

## Observed result

| Field parameter x | First four eigenvalues, ordered and rounded | TRACK_MODE result |
| --- | --- | --- |
| -3 | -9.23717474 twice; -5.14893114 twice | Helike matched at ranks [0,2) |
| about -4.6115842483 | -6.27495146 four times to shown precision | One merged [0,4) cluster; no target rank assigned |
| -5 | -6.42341617 twice; -4.78418013 twice | Same plane matched at ranks [2,4) |

At x=-5, the selected target plane differed from the reference by a maximum
principal sine of about 3e-15, consistent with the identical analytic plane up
to floating-point error. Helike is now third and fourth in ascending order
(two eigenvalues lie below her). GIGI checked the two rivals at the bottom
instead of assuming that the original lowest slots still carried her identity.
At the crossing, there is no isolated two-dimensional candidate in that
four-dimensional cluster. The mathematical model can still single out Helike
using charge; this query, which was not given charge labels, does not invent
that split.

![Left: the four lowest eigenvalues at three registered snapshots. The blue doublet is overtaken by the orange doublet, with a merged cluster in gray. Right: matching before/after projector entries in the orthonormal coframe.](evidence/track-mode/helike-mode-rank.svg)

The plot uses discrete snapshots from the live response, not interpolated
curves. Markers within a snapshot are spread horizontally for legibility.
The heatmaps show the projectors of the two returned bases, not
individual eigenvectors. A rotation inside either returned plane leaves
its projector unchanged.

The analytic checks are independent of the production eigensolver. From the
paper, the plane is the real/imaginary span of the tensor product of the two
`(1,i)` factors in the transverse axes. Orthonormalized, these columns give
a projector that can be checked against each returned basis. Their eigenvalue
is `x*x + (10*sqrt(3)/3)*x - 11/12`. At the loss point the explicit
charge -1 and +1 blocks each have lower eigenvalue `-6.42341617`.
NumPy's eigenpairs check both complete spectra; an independent projector
difference eigenproblem checks the largest principal sine of every
equal-dimensional target cluster. The tie uses the number from the published
figure dataset (x = -4.611584248322316). Solving the paper's lower-crossing
cubic independently agrees within 9e-14.

These calculations concern one supplied finite sector of the **gauge-fixed**
classical Hessian. They do not establish an all-sector minimum, a claim about
the gauge-orthogonal compression, quantum energies, or continuation between
the three states. This is a published-model replay, not new experimental data.

## Reproduce

```sql
TRACK_MODE helike_before TO helike_after ON h METRIC mass
  CHART berger_t3_sector0 OPERATOR h_plus_ggt
  FROM_RANK 0 COUNT 2 GAP 0.000001 MAX_SIN 0.001;
```

```powershell
cargo build --release --locked --bin gigi-stream
$scratch = Join-Path $env:TEMP 'track-mode-example'
New-Item $scratch -ItemType Directory -Force
python e2e/probes/track_mode_helike.py --binary target/release/gigi-stream.exe --cache "$scratch/published" --output "$scratch/replay"
python e2e/probes/track_mode_helike_plot.py "$scratch/replay" "$scratch/figure"
python scripts/track_mode_mutations.py --output "$scratch/mutants"
```

Use NumPy and SciPy for the live/oracle probe; Matplotlib regenerates the
figure. Use new output paths for every gate. The probe owns the scratch
server, retains the full HTTP input/output and a source-tree/binary-hash
receipt, and verifies that the public GQL route refuses this verb even for
allowlisted bundles. The Dockerfile's exact features are used separately
for the final compatibility build.
