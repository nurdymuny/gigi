# B7 results: β in closed form

Bee Rosa Davis · 12 December 2026 · [registration](poincare-beta-closed-form-prereg-2026-12-12.md) ·
script `research/poincare-beta-closed-form-20261212/b7_closed_form.py` · receipt `b7_closed_form.json`

**Verdict: PASS, every gate, first run.** The conjecture is now Proposition (closed form) in Paper B.

## The map

    p(v1, v2) = v2^7 + (7/√5) v1^6 v2 + 7 v1^4 v2^3 − (7/√5) v1^2 v2^5,     P(v) = ( p(v1, v2), −p(v2, v1) ).

G(X) is the SU(2) matrix whose first column is P(Xe1)/|P(Xe1)|, and β = G⁻¹dG, descended to Σ.

## Gates

| Gate | Result |
| --- | --- |
| C-group | the model's exact quaternions match the code's group to 0; generators ½(−1,−1,−1,−1) and ½(−1, φ−1, 0, φ) close to all 120 |
| C-σ | Q′ a homomorphism to 1e-16; traces equal H1-hol's Galois traces to 2e-16; they differ from **2** by up to √5 |
| E1 | equivariant holomorphic maps 2 → 2′ of degree d: dimension 0 for d = 1..6, 1 for d = 7 (exact at d = 7); exact equivariance on all 120 |
| E2 | resultant of the two components exactly 2⁴⁰/5⁴ ≠ 0, so P vanishes only at the origin (min |P| on S³ ≈ 0.97, sampled) |
| E3 | degree 49: three regular values have 49 preimages each (residual 4e-15, separation ≥ 0.34); integrated Jacobian 49.00000000000002, identity 1.0000000000000002 |
| E4 | G(Q(γ)X) = Q′(γ)G(X) for all 120 γ at 20 random X, to 9e-16 |

## What it means

β, the flat connection I found by energy descent and identified four ways, now has an explicit formula. It is a pure
gauge on the cover, G⁻¹dG, for a map of degree 49. The degree is the Chern–Simons value: 49/120 in the convention
where α, the identity map, has 1/120. The sign was a real test: an antiholomorphic intertwiner would have given
71/120.

## Scope

This is the gauge class of β; the descent reached some representative of it in its own gauge, approximately flat. 

## Literature (added after the run, not registered)

**The polynomial is classical.** It is the degree-7 icosahedral rational map of Houghton–Manton–Sutcliffe (Nucl. Phys.
B 510 (1998) 507), the map of the charge-7 Skyrmion. Battye–Houghton–Sutcliffe (J. Math. Phys. 44 (2003) 3543,
eq. 3.12) write it with a five-fold axis along z as p₇ = x⁷ − 7x⁵y² − 7x²y⁵ − y⁷, q₇ = x⁷ + 7x⁵y² − 7x²y⁵ + y⁷, and note
that its components form a basis of the second two-dimensional representation, which is **2′**. Our form is the same
map in another frame: the distribution of |P| on S³, which unitary changes of source and target preserve, agrees
(min/max 0.86066 for both; `b7_literature_check.py`). What I add is the gauge-theory reading: its homogeneous lift is
the gauge transformation whose Maurer–Cartan form is β, and 7² = 49 = 120·CS(β). I haven't found that stated.
