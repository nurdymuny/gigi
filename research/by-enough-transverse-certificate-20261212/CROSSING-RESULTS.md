# What the split does to the handoff: results

12 December 2026 · [registration](CROSSING-SPEC.md) (Amendment 1, before code) · script `crossing_check.py` · receipt
`crossing-receipt.json`

**Verdict:**
- **Run 1 FAIL**, on my checker. It required the rival-parity enclosure to sit within 1e-20 of ±1, stricter than the
  registered "exclude 0 and equal ±1". The chart vector is a nullvector only at the root, so its enclosure has the
  bracket's width ([0.999999999998, 1.000000000002]). Receipt kept: `crossing-run1-checker-tolerance.json`.
- **Run 2, with the gate as registered: PASS.**

| Result | Enclosure or value | Grade |
| --- | --- | --- |
| Quarter-turn T: B₀, B₂ fixed, B₁ → −B₁, phases 1 on charges −4, 0, +4 | exact | proved |
| Rival half-turn parity σ | +1 | certified |
| Twist diagonal shift d_t (both lines equal) | [0.223268703788, 0.223268703790] | certified |
| Rival diagonal shift d_r | [1.734082745448, 1.734082745472] | certified |
| Rival slope μ′(x_S) = r*B₀′r | [−11.387780551936, −11.387780551899] | certified |
| Crossing-point shift Δx/e² = (d_t − d_r)/μ′ | [0.132669753756, 0.132669753760] | certified |

## What it means

- **The effective problem is even in e.** The quarter-turn about the long axis sends e → −e and acts trivially on the
  three tied modes, so their effective matrix has no odd powers, and the correction to the leading order is O(e⁴).
- **The second-order matrix in the parity basis.** With σ = +1:
  - t₋₄ + t₊₄ couples to the rival through κ, where |κ| = √2|c₊| ∈ [0.167238233215, 0.167238233238];
  - t₋₄ − t₊₄ is decoupled from it at every order, by the half-turn;
  - C₂ ≅ (d_t) ⊕ [[d_t, κ], [κ̄, d_r]].
- **The handoff becomes an avoided crossing.**
  - The rival and the even combination avoid each other, with minimum gap 2|κ|e² + O(e⁴), centred at
    x_S + 0.13266975376·e².
  - The odd combination sits at the centre of that gap, so the floor's distance to the next level there is |κ|e².
  - The floor is smooth through the handoff: rival on one side, the even twist combination on the other.

## The floating-point check (Q4)

| e | min gap / (2\|κ\|e²) | relative deviation | shift relative error | middle level off the midpoint (fraction of gap) |
| --- | --- | --- | --- | --- |
| 0.02 | 1.00028018 | 2.80e-4 | 2.5e-4 | 8.9e-4 |
| 0.01 | 1.00007004 | 7.00e-5 | 8.8e-5 | 2.8e-4 |
| 0.005 | 1.00001751 | 1.75e-5 | 2.2e-5 | 7.0e-5 |

Each time e halves, the deviation falls by 4.000. Throughout the scan the three levels keep the parity order
(σ, −σ, σ), so nothing crosses.

## Scope

The coupling, the diagonal shifts, the parity, the slope and the shift coefficient are certified on the pinned bracket.
The avoided-crossing gap 2|κ|e² and the shift are leading-order asymptotics, confirmed in floating point. A rigorous
bound at finite e still needs remainder control.
