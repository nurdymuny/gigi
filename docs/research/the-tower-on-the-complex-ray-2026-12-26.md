# The Berger Tower on a Complex Ray

*26 December 2026. A research note with computed values, not proofs. It continues
[The Berger Tower at Large Stretch](the-tower-at-large-stretch-2026-12-26.md).*

**In short.** My current revision of The Lowest Note reduces the sign of the static difference at every stretch to one
inequality on a single complex ray: an integral $\mathcal R$ of the normalized response along that ray must be at most
840. I computed it, and it is about $0.034$. A sharper form of the same test asks a weighted norm of the grouped
remainder to be at most $27.7$; that norm is about $0.19$. So the last step of the proof has room by a factor of about
150 in the norm, and the estimate that closes it can afford to be crude.

## 1. The test

With $\eta=1/t$ and $\omega=e^{2\pi i/3}$, put $Y(\eta)=K+\eta^{3/2}\mathcal D(1/\eta)$ and

$$\mathcal R=\int_0^{3/4}\big|Y(\omega r)\big|^2\thinspace Q(21r)\thinspace\frac{dr}{r^{5/2}},\qquad
Q(s)=\frac{\Gamma(3/2,s)}{\Gamma(3/2)}.$$

The revision proves that $\mathcal R\le840$ implies $\mathcal D(t)<0$ for every $t>1$. It also writes
$Y=(I_{\ast}+P_{\rm ax})+H_0+Z$, and shows that a norm of $Z$ at most $27.7$ on $E=(0,7/10)$, in the same weight,
suffices.

On this ray the stretch $t=e^{-2\pi i/3}/r$ has negative real part. The proper-time sums of the tower cannot be used
there. The squared frequencies spread over more than a half-plane, so no complex cutoff damps all of them.

## 2. How I computed it

- **The block series.** The revision writes
  $\mathcal D(t)=-\tfrac{13}{12}\beta_0(t,0)+\tfrac12\partial_z\beta_2(t,0)+\sum_{N\ge2}N\big(B_N(t,0)-\beta_0(t,0)\big)$,
  where $B_N=\beta_0+O(N^{-4})$ and $\beta_2(t,0)=0$. Each $B_N$ is a second field derivative of a sum of frequencies,
  computed with the same block formula as the tower.
- **Continued to complex stretch.** I evaluate that block formula at complex $t$ without conjugating $t$
  (`scripts/lowest_note_berger_tower_ray.py`). The sector matrices become complex symmetric, so left eigenvectors take
  the place of conjugate ones. Each frequency is the principal square root, which has positive real part on the whole
  slit plane. For $\partial_z\beta_2$ the same block sums use the profile $-\sqrt\mu\thinspace\log\mu$ in place of
  $\sqrt\mu$.
- **The limits in $N$.** $\beta_0$, $\partial_z\beta_0$ and $\partial_z\beta_2$ come from fits of the blocks over $N$
  from about $12|t|$ to $40|t|$. The head of the series is summed exactly
  (`scripts/lowest_note_berger_tower_ray_driver.py`), and two fit windows are compared.

## 3. Checks

All three checks are in `series_check.log`.

- **At real $t$.** The continued block agrees with the original block formula to $10^{-14}$.
- **At complex $t$.** The series agrees with the revision's 36 certified Taylor coefficients to $1\times10^{-7}$ at $t=3$
  and at $t=2e^{-i\pi/4}$. At two points farther out the differences are $7\times10^{-6}$ and $6\times10^{-5}$, the size
  of the truncation of the 36-term series itself.
- **On the real axis.** The series reproduces the deep tower readings, to $2\times10^{-6}$ at $t=10$, $2\times10^{-3}$
  at $t=30$ and $4\times10^{-2}$ at $t=100$. The error grows with $|t|$ because the fitted $\beta_0$ is multiplied by
  roughly $\sum N$. So on the ray I keep only the points whose fit-window spread is below 5% of $|Y|$: 19 of the 25,
  those with $r\ge0.012$, that is $|t|\le83$.

## 4. The numbers. COMPUTED.

| $r$ | $\lvert t\rvert$ | $\lvert Y\rvert$ | $F=Y/\eta$ |
| ---: | ---: | ---: | ---: |
| $0.75$ | $1.3$ | $1.362$ | $-1.786+0.329i$ |
| $0.3$ | $3.3$ | $0.2015$ | $-0.434-0.512i$ |
| $0.1$ | $10$ | $0.03292$ | $+0.056-0.324i$ |
| $0.05$ | $20$ | $0.01356$ | $+0.164-0.216i$ |
| $0.03$ | $33$ | $0.00753$ | $+0.201-0.150i$ |
| $0.02$ | $50$ | $0.00485$ | $+0.216-0.109i$ |
| $0.012$ | $83$ | $0.00283$ | $+0.226-0.069i$ |

- **$F$ levels off on the ray, as on the real axis.** On the real axis $F=tU$ settles near $0.21$. Continued to the ray,
  the real-axis large-$t$ form of $F$ matches the computed values to 0.3 to 2% at $|t|$ from 33 to 83.
- **$\mathcal R\approx0.034$**, against the 840 the test allows. From $r=0.012$ to $3/4$ it is $0.0224$. Below
  $r=0.012$ it is $0.0120$ with $F$ held at its last computed value, or $0.0111$ with the continued large-$t$ form.
- **$\lVert Z\rVert_E\approx0.19$**, against the 27.7 the sharper test allows.

## 5. What these numbers are not

They are computed values, not enclosures: fits in $N$, interpolation in $r$, and a continuation below $r=0.012$. They
say the inequality holds with a wide margin. They do not prove it.

## 6. The next move

Make it a proof. The block formula is explicit, so a computer-assisted enclosure is within reach. The plan is interval
arithmetic for the block series at finitely many points of the ray on $[r_0,0.7]$, with Cauchy estimates between them.
Below $r_0$ an explicit form of the sector rate is enough, since the true contribution there is about a third of
$\mathcal R$ and the allowance is still enormous.

## Receipts

| file | what it is |
| --- | --- |
| `scripts/lowest_note_berger_tower_ray.py` | the block formula continued to complex stretch, with the two profiles |
| `scripts/lowest_note_berger_tower_ray_driver.py` | the block series in parallel: `validate` and `ray` modes |
| `scripts/lowest_note_berger_tower_ray_integral.py` | $\mathcal R$ and $\lVert Z\rVert_E$ from the ray points |
| `research/berger-tower-ray-20261226/` | the checks, the 25 ray points, the integrals, and a README with SHA-256 hashes |
