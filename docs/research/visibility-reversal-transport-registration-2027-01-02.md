# How far can I turn the error before the answer changes?

2 January 2027, Pacific time | S3f | Prediction before the transport test

I thought I had held the error still. I had held its coordinates still.

I took the two-ring error at time 0.10 and asked how far it was from
leaving every face angle unchanged to first order. I asked once with
the faces at 0.02 and once with the faces at 0.10. On the first comparison
in [S3e](visibility-reversal-geometry-registration-2027-01-01.md)
that distance fell 58.15%. I had used the same measure of length twice.

But a change of vertex gauge at 0.02 need not be a change of gauge at
0.10. I want to carry the error from one time to the other in a way
that takes gauge to gauge. Even then I have a choice. How much of a
choice would it take to change the answer?

**I predict the late two-ring error will still be less visible to the
late faces, with room for a further turn of one degree in any direction.**
I will measure exactly how much room I have. I will make a separate
call on the difference between two rings and native.

## What I already know

I know the split result in [S3d](visibility-reversal-registration-2027-01-01.md)
and the corrected result in S3e. The first S3e scorer stopped on its
identical-ruler control. The corrected scorer used the same frozen rows.
The late face term won all 108 comparisons under that accounting.

I have also seen exploratory readings with gauge removed, with distances
minimized over gauge directions, and with different ways of identifying
the two backgrounds. They include a 28.41% decrease with a direct gauge
match and a 17.80% increase after reflecting the early gauge component.
I am not predicting those numbers. In particular, a reflection that
leaves early readings alone need not take early gauge to late gauge.

I chose one degree after seeing this evidence. It is a stress on the
comparison, not an estimate of uncertainty. I keep the 0.02 log margin
from S3e. The question is new. The eight saved errors are not.

I start each error at its own time. In particular, I carry the late
error back to the early faces. Carrying the same list of numbers
forward from the early frames would answer a different question.

## What it means to carry the error

Write $a=0.02$, $b=0.10$. Fix one of the four S3e measures of length
$W=B(L_j,g_k)/\mathrm{Vol}_k$, $j,k\in\{a,b\}$. Use the same upper
Cholesky factor $C$, $C^\top C=W$, at both ends. In these coordinates
the error is $z_s=C\log(L_s^{-1}U_{m,s})$, for method $m$ at time $s$.
I never take the logarithm against the other time's links.

Let $G_s$ project orthogonally onto $\mathrm{im}(CD_s)$, the changes
of vertex gauge. Put $H_s=I-G_s$. Let $P_s$ project onto the row space
of $J_s C^{-1}$, where $J_s$ differentiates the face angles at $L_s$.
Since $J_sD_s=0$, $P_sG_s=0$. For any vector $z$ the two distances are

$$
Y_s(z)=\|P_sz\|,\qquad Q_s(z)=\|H_sz\|.
$$

I carry vectors **from late to early** by an orthogonal map $T$ with
$TG_bT^\top=G_a$. I go back by $T^\top$. Then $Q_a(Tz)=Q_b(z)$.
Adding any late gauge vector changes neither $Y_b(z)$ nor $Y_a(Tz)$.
That is the comparison I wanted. In fact equality of the two $Q$'s
for every vector forces the gauge match for an orthogonal map: look
at where each distance is zero.

This still leaves every rotation of the early non-gauge space free.
If that space contains both a visible and an invisible direction, I
could send a given nonzero non-gauge component entirely into either.
So I cannot ask for the same answer under every gauge match.

## Where I start

I use the stored edge frames to choose the gauge match closest to
leaving all coordinates alone. Form

$$
M=G_aG_b+H_aH_b,\qquad T_0=M(M^\top M)^{-1/2}.
$$

I require $M$ nonsingular. Since $G_aM=MG_b$ and $M^\top M$ commutes
with $G_b$, the orthogonal factor takes late gauge to early gauge.
For any matching $T$, $\mathrm{tr}(T^\top M)=\mathrm{tr}(T^\top)$.
In a singular value decomposition of $M$, the first trace is at most
the sum of the singular values, with equality only at $T_0$ since
they are positive. This minimizes $\|T-I\|_F$ uniquely. Neither the
errors nor the face readings enter the choice.

Now allow $T=RT_0$, where $R$ fixes early gauge pointwise and turns
**every** non-gauge vector through at most $\delta=\pi/180$. Equivalently
$\|R-I\|_2\le 2\sin(\delta/2)$ for orthogonal $R$. Rotating within gauge
would not change either distance. I use one map for both methods and
both step sizes in a given norm, and its inverse for the return.
This is a neighbourhood of one choice in specified frames. It is not
a preferred transport supplied by the flow.

## The worst turn, without sampling angles

For either method let $x_s=H_sz_s/Q_s(z_s)$ and $r_s=\|P_sx_s\|$.
These are the unit direction after removing gauge and the fraction
visible at home. For the same direction read at the other end put

$$
 c_b(T)=\|P_aTx_b\|,\qquad c_a(T)=\|P_bT^\top x_a\|.
$$

For each $s$, let $\theta_s=\arcsin c_s(T_0)$. This is the angle to
the invisible space **within the non-gauge space** at the receiving end.
The full range for that one reading is

$$
 c_s^-=\sin\bigl(\max(0,\theta_s-\delta)\bigr),\qquad
 c_s^+=\sin\bigl(\min(\pi/2,\theta_s+\delta)\bigr).
$$

Indeed the angle to a subspace changes by at most the turn. Turn in
the plane of the visible and invisible components to attain each end,
stopping at the subspace or its perpendicular. If one component vanishes,
choose a unit direction in the missing space. Both spaces must be
nonzero. For the return trip conjugate the inverse turn by $T_0$.
This argument is sharp for one direction. It need not be possible to
attain the separate extremes for several directions with the same turn.

## What would change my mind

**Primary.** For the late two-ring error (P), I require

$$
 c_{\mathrm P,b}^- > e^{0.02} r_{\mathrm P,b}.
$$

I can compare fractions because the gauge match preserves the denominator.
This is exactly the test that the log drop in distance exceeds 0.02
for every allowed turn. Equality fails. If $e^{0.02}r_b<1$, the angular
room is $\theta_b-\arcsin(e^{0.02}r_b)$. I need more than one degree.
If the target is at least one, no turn can pass, even at the centre.
Also report $\theta_b-\arcsin r_b$, the signed room before the drop
itself disappears. Give both angles for native (N) too.

For each method report $r_b,c_b(T_0),c_b^-,c_b^+$ and the percentage
drop $100(1-r_b/c_b)$ at the centre and both extremes. At $c_b=0$
report the two lengths and no percentage. A zero lower endpoint is
a valid failure of the primary test for P, not a reason to omit a row.

**Difference between methods.** Does switching faces add more to the
loss of visibility for two rings than for native, once I count the
early error too? With the early faces the fractions, in time order,
are $r_a,c_b$. With the late faces they are $c_a,r_b$. The change in
early-to-late log loss is therefore

$$
 D_m(T)=\log\frac{c_{m,a}(T)}{r_{m,b}}
       -\log\frac{r_{m,a}}{c_{m,b}(T)}
       =\log\frac{c_{m,a}(T)c_{m,b}(T)}{r_{m,a}r_{m,b}}.
$$

Report both signed contributions $\log(c_{m,s}/r_{m,s})$ and
$D_{\mathrm P}-D_{\mathrm N}$ at $T_0$. My second prediction is that
even the following conservative test will pass:

$$
 c_{\mathrm P,a}^- c_{\mathrm P,b}^- r_{\mathrm N,a}r_{\mathrm N,b}
 >
 e^{0.02} c_{\mathrm N,a}^+ c_{\mathrm N,b}^+ r_{\mathrm P,a}r_{\mathrm P,b}.
$$

If all readings stay positive this certifies a lead exceeding 0.02
for every common turn. Require all four lower endpoints positive for
this certificate. A miss fails this second prediction. It does not
exhibit a common turn that reverses the lead. Neither call rescues
the other. These are changes in log visibility, not claims about which
direction turned farther or the entire finite reversal in Table 12 of
[Reading the Curve](https://doi.org/10.5281/zenodo.25883297).

## What I will keep and check

- Use the [S3d inputs](visibility-reversal-registration-2027-01-01.md)
  from source commit `b07f2a8101e2d6fd09fbbd4f37e2c1230ddb07bc`.
  Same $n=2$, q6, P and N, 8 and 16 steps early, 40 and 80 late.
  Keep the S3d input, derivative and endpoint checks and the S3e
  mass, gauge, projection and length checks. No new trajectories.
  The S3e file `research/visibility-geometry-20270101/measure/rows.json`,
  frozen separately at `9cfe4f2a7e6d34c2b719459f214079f3d59ae06c`, has SHA-256
  `ed00967eddfc2499bda3607ab48b8b0fafcc8b3c2bf5c1ae4f4d2f5af51672e4`.
  Match all 192 original $Y,Q$ pairs within $10^{-8}$ relative
  before using the new readings. The lengths alone cannot give me
  the directions. Rebuild those from the pinned links.
- For each fixed mass use the S3e relative SVD cutoffs $10^{-10}$,
  $10^{-9}$ and $10^{-11}$, strictly above the cutoff. Require gauge
  rank 492, face rank 1920 and a positive dimension left over.
  Save the spectra and the least singular value of $M$. If that value
  is at most $10^{-8}$, stop as unresolved. No choice of a null-space
  completion. Compute the polar factor by SVD.
- Require operator norm errors below $10^{-8}$ for orthogonality,
  gauge matching, the reverse polar factor against the transpose and
  the identical-background map against the identity. Verify $Q$ is
  preserved both ways within $10^{-8}$ relative. To each saved
  unit direction $x_s$ add a unit vector from the source gauge basis
  (first retained left singular vector). Require the two distances
  at home and after transport unchanged within $10^{-8}$ absolute.
  Check the sharp endpoints by actually turning in the two-component
  plane in each direction, to $10^{-8}$ absolute in visible fraction.
  These individual witnesses are not a common transport.
- Test the scorer before use on a strict win, equality, a miss, a
  zero lower endpoint, a reversed contrast and a split. Include a
  control with different gauge lines where the identity fails the
  gauge match. Use full precision, radians and natural logs. Record
  signed left minus right margins. No padding a denominator or
  taking the log of zero. Require positive home and central readings;
  evaluate fractions by component norms and angles by atan2 of
  visible and missed non-gauge lengths.
- Freeze the 96 direction records (eight errors, four norms, three
  cutoffs) with hashes before scoring. For each prediction require
  every one of the 24 comparisons (four norms, two step sizes,
  three cutoffs). A change of call with the cutoff or a rank
  discrepancy makes the comparison unresolved. Otherwise one valid
  miss fails that prediction.
  A missing input, nonfinite measurement, undefined required reading
  or failed control stops the verdict. Report every failure.
  These are sensitivity checks on saved data, not independent trials.
- Commit the measurement and scoring code before use. Keep the
  commands, versions, input hashes, control results, raw projections,
  turn witnesses, signed margins, failures and amendments. Date and
  commit any amendment separately. Do not replace the original record.
