# Lowest Note: the shifted low block keeps the reversed order

**3 December 2026.** Rebuilt the sourced low-pair block at the two prescribed
median fields in the supplied shift receipt, at t=3, s=1.15 and mu R=1.
These are fixed-field calculations, not a determination of the equilibrium.
The [spec](lowest-note-displaced-block-spec-2026-12-03.md) and
[receipt](../../research/lowest-note-displaced-block-20261203/receipt.json)
record the inputs and tests.

## The order survives, but the mixing changes

The gap below is (lowest neutral pole minus lowest Helike pole)/2, in reduced
units. The frozen column uses the exact same displaced-field tree and pair
frequencies as the rebuilt column, but uses strengths and Coulomb contacts
from the original centre. Unlike the supplied preview, both displaced
columns here rebuild the frequencies rather than extrapolating their slopes.

| Paper g^2 | Centre gap | Displaced, frozen vertices | Displaced, rebuilt vertices | Helike pole (YM units) | Neutral pole (YM units) |
|---:|---:|---:|---:|---:|---:|
| 0.002 | -0.02787786 | -0.02918915 | -0.02900936 | 2.18992403 | 2.13190531 |
| 0.004 | -0.05112148 | -0.05323574 | -0.05275714 | 2.19909545 | 2.09358117 |

The bare ordering is still positive (+0.01253063 and +0.00851157), while the
squared j=4 detuning widens from 0.23876406 to 0.30075295 and 0.36269209.
The mass-normalized j=4 weight of the lowest neutral pole drops from 41.77%
to 38.82% at g^2=0.002 and from 46.63% to 42.26% at g^2=0.004. The lower
neutral pole is still a mixture: the Helike pole rises farther than the
neutral pole, so the gap grows in magnitude even as the j=4 weight drops.
Refitting the vertices rather than freezing them lifts the neutral pole
more than it lifts Helike and thus moderates that change in the gap.

## Gates and limits

The direct pencil and the independent Schur roots agree to 8.9e-16 at the
rebuilt fields. The cluster charge inventory is unchanged; the worst
squared principal overlap with the centre exceeds 0.9999956. Eleven focused
tests passed, the shifted neutral cases reject the six original mutations,
and putting the centre strengths and contacts back fails parity in both
channels at both fields. The projected-Hessian difference checks the
transported-frame derivative; deleting the slice-motion term fails it.

The [supplied driver](../../research/lowest-note-displaced-block-20261203/input/centre_force.py)
and both input JSON receipts are preserved with their original bytes.
The matched-fit zero-step extrapolation in that supplied evidence supports
the centre heat derivative (worst shown discrepancy 0.00181); it does not
resolve the difference from the archived heat-integral extraction. The
original breathing target is still missed, and the widest orthogonal log
deviation in the supplied free fits is +0.353%, above the existing 0.2%
gate. Fixing the log coefficient is a sensitivity control, not an
independent pass of that gate. The original
[equilibrium hold](lowest-note-centre-force-results-2026-12-03.md) remains.
No fast force was recomputed, no high-sector or field grid was run, and no
all-channel spectrum, nonlinear equilibrium, or finite kappa follows here.

## Replay

From the checkout root, run with NumPy and SciPy and choose a fresh output
path (the driver refuses to overwrite a receipt). Use one BLAS thread.

```text
python -B scripts/check_lowest_note_displaced_block.py research/lowest-note-kinetic-log-20261203/input/fast_blocks.py research/lowest-note-displaced-block-20261203/input/centre_force.py research/lowest-note-displaced-block-20261203/input/centre_force.json research/lowest-note-displaced-block-20261203/input/centre_shift.json research/lowest-note-kinetic-low-block-20261203/receipt.json research/lowest-note-paper-coupling-20261203/receipt.json --out displaced-block-replay.json
```
