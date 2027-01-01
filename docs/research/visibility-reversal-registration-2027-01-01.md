# Which error turned?

1 January 2027 | S3d | Prediction registered before the new measurements

I took the same two solutions and changed what I read. At the last sample
the two-ring force was about 2% ahead on the links and 59% ahead on the
face angles. At the first sample it was 20% ahead on the links and 13% on
the faces. Which error moved? I cannot tell from those percentages alone.

I predict that **more of the two-ring error moved into directions the
face angles miss**, even after I take out changes of gauge. The competing
prediction is that the native error turned further into directions the
faces see. Both can happen. I am making a stronger bet: the first change
will outweigh the second and the other contributions combined, whichever
end of the run I take my ruler from.

I know the [November predictions](../RICCI_SU2_PG_FLOW_LONG_WINDOW_SPEC.md),
[results](../RICCI_SU2_PG_FLOW_LONG_WINDOW_RESULTS.md), the five pairs
of errors and the final alignment. This is a new question about old runs.
The projection measurements and the comparisons with the ruler held fixed
are prospective. I am not predicting the reversal after seeing it.

## What stays fixed

I use only the $n=2$, $q6$ runs on the moving Berger metric, at
$a=0.02$ and $b=0.10$. Methods are native (N) and two rings (P).
The source and every input path below are fixed at
`b07f2a8101e2d6fd09fbbd4f37e2c1230ddb07bc` in this repository.

| Reading | Directory under `research/` | Primary | Half step |
|---|---|---:|---:|
| Early | `su2-cayley-20261118/` | 8 steps | 16 steps |
| Late | `su2-long-window-20261119/` | 40 steps | 80 steps |

Use `L1_{native,pg}_N{steps}.final.npy` and the matching `.json`.
The early states are the short runs, not states inferred from a scalar
error. Check them against the corresponding prefix of the long runs.
The half step is a sensitivity check, not an independent sample.
No new trajectories, fitted cutoffs, intermediate states or other levels.

Use `research/ricci-checkpoint-20261117/MANIFEST.json` to verify the
`ricci-shape-regular-20261117/berger/level1_berger_q6` input and output.
Keep the edge order, orientation and vertex frames. Use `Metric(t_end=s)`
and the exact links, mass, volume, quaternion convention and `face_angles`
of `scripts/ricci_su2_pg_flow.py` at each endpoint $s$. Read every cell's
four faces, with the original multiplicities. No gauge alignment chosen
after seeing the errors.

## One change at a time

Let $L_s$ be the exact links, $U_{m,s}$ the saved links, and $\Theta$ the
list of face holonomy angles. For either method write

$$
 d_s=\log(L_s^{-1}U_{m,s}),\qquad
 C_s^\top C_s=B(L_s,g_s)/\mathrm{Vol}_s,\qquad
 E_s=\|C_s d_s\|,\quad F_s=\|\Theta(U_{m,s})-\Theta(L_s)\|.
$$

Use the upper Cholesky factor. The common denominator in the face-angle
ratio cancels between methods at each time. My measure of the reversal is

$$
 V_s=\frac{F_{\mathrm P,s}/E_{\mathrm P,s}}{F_{\mathrm N,s}/E_{\mathrm N,s}},
 \qquad D=\log(V_a/V_b).
$$

Freeze the ruler at $r=a$, then repeat at $r=b$. Take each $d_s$ as it
stands in the stored link coordinates. At the frozen links form

$$
 J_r d=\left.\frac{d}{du}\Theta(L_r\exp(u d))\right|_{u=0},
 \qquad A_r=J_r C_r^{-1},\qquad z=C_r d_s .
$$

This compares tangent directions using the same edge frames, not a
claim of canonical transport between two connections. Let $P$ project
orthogonally onto the row space of $A_r$. Let $G$ project orthogonally
onto the span of the whitened infinitesimal changes of vertex gauge.
Use the derivative of $g_i L_{ij}g_j^{-1}$ at the identity, in the same
log coordinates, and `vertex_ids` from `scripts/ricci_su2_recovery.py`.
Conjugation leaves the angles alone, so $PG=0$ in exact arithmetic.

For each error I want three lengths: $\|Gz\|$, $\|(I-G-P)z\|$ and
$\|Pz\|$. The middle one is the part the faces miss to first order
that a change of gauge does not explain. My primary fraction is

$$
 v=\frac{\|Pz\|}{\|(I-G)z\|}.
$$

It is a fraction of length, not squared length. A fall in $v$ means
more of the direction left after gauge removal lies in that middle
space. It need not mean the absolute error there grew.

## The account has to balance

A direction can stay visible and give a weaker reading. The ruler
itself can also change. I will keep both effects in the account.
Write $S_r(d)=\|J_r d\|/\|C_r d\|$. Then, for each $m,s,r$,

$$
 \frac{F_s}{E_s} =
 \underbrace{\frac{\|(I-G)z\|}{\|z\|}}_{h}
 \cdot v\cdot
 \underbrace{\frac{\|J_r d_s\|}{\|Pz\|}}_{k}
 \underbrace{\frac{S_s(d_s)}{S_r(d_s)}}_{w}
 \underbrace{\frac{F_s}{\|J_s d_s\|}}_{f}.
$$

Here $h$ keeps track of gauge, $k$ of the response per visible unit,
$w$ of changing the links and mass used as the ruler, and $f$ of the
difference between the finite and first-order readings. This is an
identity, not a linear approximation to the recorded reversal.

For any factor $x$, put $\Delta_m x=\log(x_{m,b}/x_{m,a})$ at the same
fixed $r$. Score the two explanations separately:

$$
 T=-\Delta_{\mathrm P}v,\qquad N=\Delta_{\mathrm N}v,\qquad
 R_x=\Delta_{\mathrm N}x-\Delta_{\mathrm P}x,\qquad
 D=T+N+R_h+R_k+R_w+R_f .
$$

The signs matter. If native just holds its ground while two rings lose
visibility, I count that as movement by two rings, not a gain by native. I will report
both fractions and both methods' changes for every factor.

## What would change my mind

Use natural logs. Set $S=|R_h|+|R_k|+|R_w|+|R_f|$. I require a lead of
$0.02$ log units beyond the other terms, a decision margin, not a
confidence interval. I take absolute values so that cancellation between
different effects cannot win the comparison for me.

- **Two rings:** $T>|N|+S+0.02$. This is my prediction.
- **Native:** $N>|T|+S+0.02$. This is the rival prediction.
- **Neither dominates:** otherwise. If both $T$ and $N$ exceed $0.02$,
  report joint movement. Give every signed term even when neither wins.

These calls require $V_a>1$ and $V_b<1$. If not, record no reversal for
that step size. I require the same winner at both frozen endpoints and
both step sizes. A primary win explains more than half of $D$ under
this accounting. A valid miss anywhere fails my prediction. A split
decision is not a win for the rival. Report dependence on the ruler or
step separately. No choice of a preferred endpoint after the fact.

## Checks before scoring

- Verify the pinned inputs. Require positive definite masses, unit link
  quaternions to $10^{-9}$, positive scalar part above $10^{-8}$ for
  every relative link and vector part of norm above $10^{-8}$ for each
  exact face holonomy. No sign switch or derivative at a cusp.
- Reproduce each saved $E$ and gauge-invariant ratio and match each
  early pair to its long-run prefix to $10^{-6}$ relative. Use the
  short run's state and exact links for the early calculation. Check the
  late mass cosine and difference over native against `error_split.json`
  to the same tolerance. Report failures; do not replace a state.
- Use analytic angle derivatives. Check $J_r d$ against the centred
  difference on $L_r\exp(\pm u d)$ for each crossed direction scaled
  to $\max_e\|d_e\|=1$, at $u=10^{-5},10^{-6}$. Require relative
  vector error at most $10^{-5}$ at the smaller step. Save both errors.
- Project by SVD in whitened coordinates. Retain singular values strictly
  above $10^{-10}$ times the largest of each matrix (the angle map
  and the map from vertex gauge to whitened edge increments). Repeat the decision
  at $10^{-9}$ and $10^{-11}$. Save ranks and spectra. Require
  $\|A_rG\|_F/\|A_r\|_F$ and $\|PG\|_2$ below $10^{-8}$, squared length
  closure relative to $\|z\|^2$ within $10^{-8}$, and absolute log
  closure within $10^{-8}$. A unit leading right singular vector of
  $A_r$ must project to itself under $P$ and a unit leading left singular
  vector of the whitened gauge map to zero, both to $10^{-8}$ in norm. Test the decision rule on both winners,
  a tie and a no-reversal case before using the measurements.
- A missing input, failed control, undefined logarithm or ratio, or
  nonfinite value stops the verdict. Cutoff-dependent ranks or calls
  make the result unresolved. Do not add a small number to rescue a
  denominator. Preserve the first failure.

I will commit the measurement and scoring code before use, then freeze
the unscored rows and their hashes before scoring. Keep commands, versions,
inputs, controls, signed contributions and all failed attempts. The
November predictions stand as recorded. This test can locate a change
in visibility at two endpoints. It cannot establish what drove the flow
between them, or identify a common mass error by subtraction.
