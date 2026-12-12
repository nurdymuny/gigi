# REG-3 results: the high sectors close by proof, for every squashing

Bee Rosa Davis · 12 December 2026 · [registration](poincare-instanton-regularity-R3-rigorous-prereg-2026-12-12.md) ·
script `research/poincare-floer-20261210/reg3_rigorous.py` · receipt `reg3_rigorous.json`

**Verdict: PASS, first run.** (The first launch crashed while writing the receipt, on a numpy boolean JSON could not
serialise, after printing the same table; the fix was one cast, and the rerun is the receipt.)

## The constants, exactly

The instanton lies in the forward-invariant box 0 ≤ a, b ≤ 1. The connection term is linear in M, so its norm along the
path is at most its largest value at the box's corners. Exact computation (sympy) gives:

- X(t) ≤ (1 + √(1 + 8t))/√t. This is the norm at α = (1, 1); the other corners give 2/√t, 2√2 and 0. Because the path
  starts at α, the bound is sharp: it equals the numerically computed value at t = 0.4, 1 and 3.
- Y(t) ≤ 4 + 4√2/√t, from |ȧ| ≤ 2√t and |ḃ| ≤ 2/√t on the box and the direction norms 2/√t and 2√2.
- β(t) = 4√t + 2|t − 2|/t, from the exact singular values of the three 4 × 4 matrices B_l.

## Where the proof takes over

| t | 0.1 | 0.2 | 0.4 | 0.5 | 1 | 2 | 3 | 5 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| j₀(t) | 41 | 23 | 14 | 13 | 10 | 15 | 26 | 53 | 143 |

j₀ ≤ 36 for 0.12 ≤ t ≤ 3.86 on a scan of step 0.01. Every sector j ≥ j₀(t) is invertible, for every t > 0, by
proof. As predicted, j₀ grows away from the round metric in both directions.

## Controls

- The numerical instantons at t = 0.4, 1, 3 stay in the box to 1.4e-14.
- The rigorous X and Y bound REG-2's computed values from above. X is equal to them; Y is larger by a factor of about 5,
  the price of not integrating.
- The exact corner norms and β agree with floating point to 1.8e-15.

## What changes

At the round metric every surviving sector except 0 is now proved; sector 0 is REG-1's computation. At t = 0.4 the
computed sectors left are 0 and 12; at t = 3, 0, 12, 20 and 24. Regularity of sector 0, and of the low sectors at
other squashings, remains numerical.
