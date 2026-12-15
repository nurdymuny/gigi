# Stage D, square 1b: the relaxed background on level 1 (results)

Bee Rosa Davis · 15 December 2026 · Results of the registered square
([registration](lattice-stageD-square1b-registration-2026-12-15.md), `37f1c2ac`).
- The certification script was committed before the level-1 run (`88fb5081`).
- The scorer and a post-hoc diagnostic were committed before the diagnostic's own run (`b718fb31`).
- Receipts are in `research/lattice-bridge-20261214/`; the scoring is `stageD_square1b_score.py` →
  `stageD_square1b_score.txt`.

## In plain words

**Finding the true critical point barely moves either error.** Relaxing from the restricted midpoint to the lattice's
own critical point raises the centre and the split slightly, and both increases are certified. Of the individual lines,
only the upper one's rise is certified ($+2.1$ to $+4.2\times10^{-6}$). The lower line moves up in the point estimates
($+6.8\times10^{-7}$), but its two enclosures overlap (`stageD_square1b_lines.py` → `stageD_square1b_lines.txt`).

| | change | as a fraction of the error | as a fraction of the threshold |
|---|---|---|---|
| centre error $c$ | $+0.9\times10^{-6}$ to $+3.0\times10^{-6}$ | at most 0.005% | at most 0.05% of 0.0055 |
| split $d$ | $+0.4\times10^{-6}$ to $+4.6\times10^{-6}$ | at most 0.06% | at most 0.6% of 0.00074 |

**So the restricted midpoint remains a useful fixed-slice benchmark.** That is the gate-3 outcome, decided in advance.

**Off-shell is not the same as moving.**
- Square 1's gauge coupling, 3% of the split, said the background was off-shell. It did not say how far the spectrum
  would move.
- At the critical point the coupling falls from $2.4\times10^{-4}$ to $3.5\times10^{-14}$, and the full gradient from
  0.22 to $6.6\times10^{-13}$.
- The doublet moves by less than 0.1% of the split.

**The critical point is certified, not just found.**
- The symmetry-fixed space is one-dimensional. There are six invariant directions; the mirror flips five of them, and
  its trace on them is $-4$.
- Along the remaining direction the derivative of the action has exactly one root nearby: $t^\ast=3.395949\times10^{-4}$,
  pinned to $\pm2\times10^{-12}$, with the curvature 653.2 certified on the whole interval back to the midpoint.
- By symmetric criticality that root is a full critical point, and the diagnostic confirms it numerically.

**For level 2: compare like with like.** Either branch is fine at level 2. Restricted-to-restricted is the cheaper
benchmark of the discretization at a prescribed field.

## Scoring

| | registered | result | verdict |
|---|---|---|---|
| 1a | fixed space: 6 $\Gamma$-invariant directions, 1 $K$-invariant | 6 and 1 (table below); integer traces with rounding $\le1.7\times10^{-12}$ and $\le1.4\times10^{-11}$ | pass, as predicted |
| 1c | a unique root, $t^\ast>0$, between $3.6\times10^{-5}$ and $2.7\times10^{-3}$ | $t^\ast\in[3.395949038\times10^{-4},\ 3.395949083\times10^{-4}]$, unique on $J=[-10^{-9},\,3.396\times10^{-4}]$ | pass, as predicted (first-order estimate $3.3954\times10^{-4}$) |
| 2, relaxed | parities $+1$ below, $-1$ above; counts 0, 18, 18; $\sin\theta_{\max}\le0.02$ | $+1$ / $-1$; 0, 18, 18; $\le0.009722$ | pass: the same doublet |
| 2, control | re-certifies square 1 | identical enclosures; parities $+1$ / $-1$ (now by counting); $\le0.009462$ | pass, as predicted |
| 3 | $\lvert\Delta c\rvert<0.0055$ and $\lvert\Delta d\rvert<0.00074$ decides | $\Delta c\in[+8.565\times10^{-7},\,+2.9690\times10^{-6}]$, $\Delta d\in[+3.569\times10^{-7},\,+4.5818\times10^{-6}]$: both below | **the restricted background remains a benchmark** |

**My registered lean** was that the centre change would fall below its threshold and the split change was undecided.
Both fell far below. My rough sense that the split might come near its threshold was off by more than two orders of
magnitude.

## Gate 1: the critical point

**The fixed space**, by orbit and stabilizer:

| link orbit | stabilizer | fixed vectors | mirror trace on them |
|---|---|---|---|
| 1,440 links | 10 | 1 | $-1$ |
| 2,400 | 6 | 1 | $-1$ |
| 3,600 | 4 | 2 | 0 |
| 3,600 | 4 | 1 | $-1$ |
| 1,200 | 12 | 1 | $-1$ |
| **total** | | **6** | **$-4$** |

The mirror maps every orbit to itself. The $K$-invariant dimension is $(6-4)/2=1$.

**The curve.**
- $f'(0)=-0.2218357$, which is square 1's gradient norm, as it must be.
- $f''(0)=653.236305$. That is the pilot's fourth invariant-block eigenvalue, 653.236305, to $6\times10^{-13}$. So the
  relaxation runs along that invariant mode.
- Newton took 3 steps, to $\tilde t=3.395949060818779\times10^{-4}$.
- At $\tilde t$:
  - $f'=5.1\times10^{-15}\pm7.3\times10^{-10}$;
  - $f''=653.2363055\pm6.1\times10^{-9}$;
  - the global bound is $L_3=42.28$;
  - so $\lvert f''\rvert\ge653.2219$ on all of $J$ from a single expansion;
  - and the bracket half-width is $r=2.24\times10^{-12}$.

**Carried into gate 2.** The relaxed background is enclosed in 50-digit intervals, including the invariant direction's
error ($1.6\times10^{-11}$). The double copy is within $2.1\times10^{-13}$ per entry of the exact relaxed background;
that figure is dominated by the bracket, $r\max_e\lvert x_e\rvert$. At the control the figure is $6.8\times10^{-16}$.

## Gate 2: the same doublet at the critical point

| | control (restricted midpoint) | relaxed critical point |
|---|---|---|
| lines | 6.051396143456, 6.058783639532 | 6.051396821505, 6.058786786947 |
| counts below 6.0 / 40 / 79 / the midpoint | 0 / 18 / 18 / 9 | 0 / 18 / 18 / 9 |
| parity counts, even part (201 dims): below the midpoint / below 40 | 6 / 9: lower $+1$, upper $-1$ | 6 / 9: lower $+1$, upper $-1$ |
| odd part (231 dims) | 3 / 9 | 3 / 9 |
| overlap, $\sin\theta_{\max}$ | $\le0.009462$ (computed 0.009454319) | $\le0.009722$ (computed 0.009457345) |
| centre error $c$ | $[0.0550898353,\ 0.0550899477]$ | $[0.0550908042,\ 0.0550928042]$ |
| split $d$ | $[0.0073873836,\ 0.0073876085]$ | $[0.0073879654,\ 0.0073919654]$ |
| enclosure half-width | $5.62\times10^{-8}$ | $1.00\times10^{-6}$ |

**Why the relaxed enclosures are wider.**
- The background error carried there is 300 times the control's.
- That error enters the projector and block-basis bounds, so $e_A$ becomes $4.1\times10^{-8}$ against the control's
  $1.3\times10^{-9}$.
- The relaxed overlap bound is wider for the same reason: the pair term is $2.6\times10^{-4}$ against $7.9\times10^{-6}$.
- All of this is the bracket, carried as registered rather than rounded away. None of it touches the decision.

**Re-derived constants (registered change).** At the control:

| constant | corrected | square 1's formula |
|---|---|---|
| $\lVert dH\rVert$ | $2.79\times10^{-12}$ | $9.97\times10^{-12}$ |
| $\lVert dG\rVert$ | $8.05\times10^{-14}$ | $2.44\times10^{-14}$ (understated 3.3×) |
| projector bound | $9.52\times10^{-13}$ | $2.61\times10^{-13}$ |

With the corrected constants, square 1's enclosures come out identical. Square 1's verdicts stand, and its angle bound
moves from 0.009460 to 0.009462.

## Diagnostic: the relaxed point is critical in every direction (post hoc, not scored)

The supplement's code, unchanged, applied at the relaxed background:

| | restricted midpoint (square 1) | relaxed point |
|---|---|---|
| $\lVert\nabla S\rVert_{M_1^{-1}}$ | 0.2218 | $6.6\times10^{-13}$ |
| doublet–gauge coupling | $2.38\times10^{-4}$ | $3.5\times10^{-14}$ |

This is an independent numerical check of the symmetric-criticality argument. Gate 1 certifies only the one invariant
direction; the full gradient vanishes too.

## What it means for level 2

**The registered reading (§7) applies.** The restricted background remains a benchmark, so level 2 can be registered on
either branch.
- Restricted-to-restricted is the cheaper benchmark of the discretization at a prescribed field. On level 1 it differs
  from the physical (relaxed) answer by less than 0.06% of either error.
- Whatever level 2 uses, it compares like with like.

**One thing to check at level 2 registration.** A finer mesh has more link orbits, so the symmetry-fixed space may have
more than one dimension. Gate 1 would then need a several-variable root with a several-variable certificate (for
example Krawczyk), not this one-variable bracket. This matters only if level 2 uses the relaxed branch.

## Disclosures

1. **Environment.**
   - Docker's engine stopped creating containers during this session. `docker info` still answered, but container
     creation hung, even for a minimal Alpine container.
   - I ran square 1b with the host's Python 3.11 (numpy 1.26.4, scipy 1.10.1, mpmath 1.3.0), with nothing downloaded
     or installed.
   - The control was recomputed in that same environment, so the comparison does not mix environments. It reproduces
     square 1's lines to 12 digits (one last-digit difference) and its intervals exactly.
2. **Two changes after level-0 testing, before the commit.** No level-1 computation came before `88fb5081`.
   - The development test at $s=0.35$ first failed to certify, because the initial bracket window was smaller than the
     achievable bracket. I made the window adaptive.
   - I loosened Newton's stopping rule from $10^{-15}$ to $10^{-14}$ relative, to stop at rounding-level steps.
3. **The level-0 development tests**, as registered:
   - at $s=\tfrac12$ the fixed space is a point, so the midpoint is critical by symmetry;
   - at $s=0.35$ the certified root lands at $s^\ast\in[0.49999997,\ 0.50000003]$, which contains $\tfrac12$.
4. **The diagnostic** is post hoc and not scored.
5. **Correction after review.** The first version of this note said that relaxing raises both lines. That holds only in
   the point estimates. The certified increases are in the centre, the split and the upper line; the decision is
   unchanged.

## Receipts

| file | what |
|---|---|
| `stageD_square1b.py` → `stageD_square1b_level1.json`, `.log` | gates 1–3 on level 1 |
| `stageD_square1b_level0_s0.5_dev.*`, `stageD_square1b_level0_s0.35_dev.*` | the development tests |
| `stageD_square1b_diagnostic.py` → `stageD_square1b_diagnostic_level1.json`, `.log` | the full gradient and the coupling at the relaxed point |
| `stageD_square1b_score.py` → `stageD_square1b_score.txt` | the scoring above, read from the receipts |
