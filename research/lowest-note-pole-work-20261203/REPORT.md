# Helike pole work: status at pause, 3 December 2026

## Summary

The lowest neutral root lies below the lowest root in Helike's channel in every case computed so far, at g² = 0.002 and 0.004. This holds within the one-loop pole equation with two retained pairs. It is not a dressed-order verdict.

What this block of work added:

- 97.6% of the kinetic difference Δk_rem = +9.311449 comes from the near-null eigenvalue ν of Γ†Γ in the sector j = 2, and 99.3% of that part sits on Helike. With it placed there the gaps are −0.069839 (g² = 0.002) and −0.090486 (g² = 0.004).
- In that allocation the lowest root in Helike's channel is the j = 2 pair (slow share 0.036 and 0.007). The gap then compares the neutral root with a pair-dominated root. The Helike slow level sits above the pair level.
- Neither retained pair carries a 1/ν term large enough to matter. The pair terms move no gap by more than 0.0006.
- The log slopes of the static curvature match β·K_u for both directions. This is stage 1 of the calculation that puts k and H in one scheme.

Not done: stage 2, the finite parts of H_u and k_u in one scheme. That is what fixes the common kinetic normalization. Three points have to be settled before it runs; they are listed under "Before stage 2".

One declared prediction was wrong, and one gate was restated twice after output. Both are in the gate ledger.

## Setting

- Berger sphere with t = 3. Sourced centre M0 = 1.15·M_MC = diag(1.32790562, 2.3, 2.3). Couplings g² = 0.002 and 0.004, with γ = 8g².
- Roots are in the units of the scripts. A gap is (lowest neutral root − lowest Helike root)/2.
- The retained block at the two displaced fields M* is the one in the displaced-block receipt, copied into `pole_evaluation.py`.
- Original numerical environment (Python 3.10.12, NumPy 2.2.6, SciPy 1.15.3).

Pole equation, as checked earlier:

    z² Z_u = Ω_u² + γ H_u + γ [χ_cl(0) − χ_cl(z)] − γ z⁴ T_u(z)
    Z_u = 1 − γ C_cl,u + γ k_rem,u
    χ_cl(z) = Σ_pairs 2ΔS / (Δ² − z²)

## Results

### 1. Pole evaluation (pole_evaluation, registered earlier)

Inputs: Δk_rem = +9.311449 at the centre, ΔH = +1.45 (supplied by Bee, never recomputed here), T_u from sectors j ≤ 120. The raw-route Δk at the two M* is 9.450301 and 9.592413.

| Case | g² = 0.002 | g² = 0.004 |
|---|---|---|
| Rebuilt block | −0.029009 | −0.052757 |
| + remaining pair response | −0.028862 | −0.052407 |
| + ΔH | −0.026751 | −0.048368 |
| + Δk, k̄ = 0 | −0.088186 | −0.136507 |
| + Δk, all on Helike | −0.069597 | −0.090009 |
| + Δk, all on breathing | −0.080329 | −0.146249 |

Linearized, the last three rows are −0.090381, −0.069286, −0.092244 and −0.148392, −0.089870, −0.189347. Bee reproduced the six gaps from the saved tables to 1.8e-9 and found −0.15411 at g² = 0.004 between the allocation endpoints, so the three allocations are sensitivity points, not bounds.

### 2. Squared Gauss charge of the j = 2 pair (pair_gauss_check)

With g the three near-null modes of Γ†Γ in the sector j = 2, and the charge applied in the whole space before squaring:

    H_C(ν) = (γ/2ν) Σ_g ρ_g† ρ_g,     (t_g)_MN = ⟨v_M| [λ_g, ·] |v_N⟩
    τ_MN = −(i/2) (ω_M + ω_N)/√(ω_M ω_N) · t_MN
    (κκ†)_AB = ¼ Σ_M (ω_M − ω_A)(ω_M − ω_B)/(√(ω_A ω_B) ω_M) · t_AM conj(t_BM)
    one quantum:  D_N = Σ_g [ (τ†τ)_NN + (κκ†)_NN ]
    pair Ψ:       D_P = Σ_g [ ‖τΨ + Ψτᵀ‖² + 2 tr(Ψ†κκ†Ψ) ]
    energy shift: (γ/2ν)·D

At the centre, with δ(ω²) = γ·ω·D/ν:

| State | D | δ(ω²)/γ |
|---|---|---|
| Helike quantum | 1.997667 | 31.116 |
| Breathing quantum | 0.041864 | 0.662 |
| Lone j = 2 cluster quantum | 1.984440 | 32.235 |
| Charge-two pair | 0.013094 | 0.2127 |

The pair value is a cancellation: one-body 3.968880, two-body −3.955786. D_pair/ν is 0.09355 at s = 1.15 and 0.10117 at s = 1.0002, so the pair's Coulomb shift stays finite as ν → 0. In the limit s → 1⁺ the one-body and two-body parts go to 4 and −4, and D → 2 for one quantum. This is the fixed-field squared-charge form. For Helike the pole equation's 1/ν part is larger by a factor of about 1.245 in the limit s → 1.

### 3. Each pair's own term in the pole equation (pair_terms_pole)

Pairs: H2 (Helike, j = 2), C2 (breathing, j = 2), C4 (breathing, j = 4). State set: sectors 0, 2, 4, 6. Each pair level is shifted by γ·D_P/(2ν), with D_P and ν at each M*.

| At M* | g² = 0.002 | g² = 0.004 |
|---|---|---|
| ν | 0.137836 | 0.135720 |
| D of H2 and of C2 | 0.012632 | 0.012179 |
| D of C4 | 0.027551 | 0.026119 |
| Shift of H2 and C2 levels | +0.000733 | +0.001436 |
| Shift of C4 level | +0.001599 | +0.003079 |

Gaps with the pair terms off and on:

| Case | g² = 0.002 | g² = 0.004 |
|---|---|---|
| Rebuilt block | −0.029009 → −0.028717 | −0.052757 → −0.052182 |
| + Δk, k̄ = 0 | −0.088186 → −0.088179 | −0.136507 → −0.136837 |
| + Δk, all on Helike | −0.069597 → −0.069640 | −0.090009 → −0.090069 |
| + Δk, all on breathing | −0.080329 → −0.080217 | −0.146249 → −0.146109 |

The control, with the static curvature held instead of the first-order curvature, differs from these by at most 0.000016.

C4 does carry a 1/ν term: its D goes to a constant (0.0262) as s → 1⁺, where the D of H2 and C2 goes to zero like ν. The coefficient is small against 2 for the Helike quantum. At the centre the shifts of the squared frequency are 31.116γ (Helike quantum), 0.662γ (breathing quantum), 0.2127γ (H2 and C2) and 0.4696γ (C4).

The shift is first order in each pair's Coulomb term and keeps only the 1/ν part.

### 4. Split of k by the near-null mode (kinetic_nu_split)

In the sector j = 2, for each of the 3 labels, (Γ†Γ)⁻¹ = λλ†/ν + R. For any X built from (Γ†Γ)⁻¹, X^ν = X − X[(Γ†Γ)⁻¹ → R].

    c_n = v_n† N† (∂_u Γ) λ,        h_n = v_n† N† H Γλ / √ν
    Q^ν_nn = |c_n|² / ν,            B^ν_nm = c_n conj(h_m) / √ν,     K′_R = K′ + B^ν + B^ν†
    C^ν_u = (9/2ν) Σ_n |c_n|² / ω_n
    P^ν_u = 3 Σ_nm ( |K′_nm|² − |K′_R,nm|² ) / ( 4 ω_n ω_m (ω_n + ω_m)³ )
    k^ν_u = P^ν_u − C^ν_u

    Δk_R = Δk_rem − (k^ν_C − k^ν_H)
    k_rem,H = k^ν_H + k̄_R − Δk_R/2,      k_rem,C = k^ν_C + k̄_R + Δk_R/2

At the centre:

| | Helike | Breathing |
|---|---|---|
| C^ν | 9.178445 | 0.062958 |
| P^ν | +0.029915 | +0.000317 |
| k^ν | −9.148531 | −0.062640 |

Δk_R = 9.311449 − 9.085890 = +0.225559. The retained cluster carries no ν-part. The point k̄_R = 0 is the old k̄ = −4.605586; "all on Helike" was −4.655724. The split moves the reference point of the same one-parameter family. It does not fix k̄_R.

| Row | g² = 0.002 | g² = 0.004 |
|---|---|---|
| k̄_R = 0 | −0.069839 | −0.090486 |
| k̄_R = −Δk_R/2 | −0.069295 | −0.089416 |
| k̄_R = +Δk_R/2 | −0.070385 | −0.091562 |
| k̄_R = 0, linearized | −0.069543 | −0.090397 |
| k̄_R = 0, k^ν and Δk at M* | −0.069899 | −0.090564 |
| k̄_R = 0, pair terms on | −0.069883 | −0.090550 |

At k̄_R = 0 the lowest Helike-channel root is 2.271827 and 2.275203, with slow share 0.036 and 0.007. The Helike slow-level estimate is 2.3763 and 2.6371 (2.3484 and 2.5091 linearized). The lowest neutral root is 2.132148 and 2.094232, with slow share 0.610 and 0.574. Z_H is 0.842 and 0.683.

### 5. Static curvature, stage 1: log slopes (static_log_check)

    E(ε; M) = −(1/4√π) Σ_j (j+1) Σ_n ∫_ε^∞ dτ τ^(−3/2) exp(−τ μ_n(M))
    H_u(ε) = d²/dx² E(ε; M0 + x·u) at x = 0
    dH_u/d ln ε = d/dx of  −(√ε/4√π) Σ_j (j+1) Σ_n (K′_u)_nn exp(−ε μ_n)

The x-derivative is taken by central differences at ±h and ±2h with h = 0.002, combined by Richardson. Sectors j = 1 to 165, the 24-point grid from 0.002 to 0.04. β = 1.587713.

| | Helike | Breathing |
|---|---|---|
| Ω_u² | 4.753333 | 4.898755 |
| Σ_u (source curvature) | −0.720000 | −0.447673 |
| K_u = Ω_u² − Σ_u | 5.473333 | 5.346428 |
| β·K_u | 8.690084 | 8.488595 |
| Limit of dH_u/d ln ε | 8.689953 | 8.493811 |
| Ratio | 0.99998 | 1.00061 |
| D_h against D_2h | 1.4e-5 | 9.0e-6 |

K_u agrees three ways: Ω² − Σ, the unsourced model Hessian, and the magnetic field of `fast_blocks.py`. The 5.336 quoted in earlier notes is the unsourced Hessian's own eigenvalue (5.3362), a slightly different direction from the sourced breathing direction.

No finite part, H_u or ΔH was formed in this stage.

## Gate ledger

| Run | Outcome |
|---|---|
| pair_gauss_check | Gates 1 to 5 pass: 1.6e-15, 3.5e-14, 1.1e-14; 4.4e-15; 2.3e-11 (bound 1e-10); 1.6e-15; limits within 1e-6 at s = 1.0002 |
| pair_terms_pole | Gates 1 to 6, 8, 9 pass: 6.4e-14; 5.7e-15; 4.7e-11 (bound 1e-10); 2.2e-15; 9.2e-15; 4.4e-15; 5.2e-14; pencil 8.9e-16. Gate 7 fails |
| kinetic_nu_split | Gates 1 to 4 pass: 4.9e-14; 9.88387, 9.17845, 0.53038; 0.207050 against 0.20705; 4.4e-16 |
| static_log_check | Gates 1 and 2 pass: ratios 0.99998 and 1.00061 (tolerance 0.2%); steps 1.4e-5 and 9.0e-6 (bound 1e-4) |

Misses and changes after output:

- pair_terms_pole, gate 7 (limit s → 1⁺). Targets 2, 0, 1 for D of a lone j = 4 quantum, of C2 and of C4. Results 1.513112, −1.3e-7, 0.026224. Two of three missed. The gate text is unchanged. The premise ignored the slice: the image of a j = 4 quantum under the three generators has norm 2.000000 = 1.500000 inside the cluster + 0.007535 in other slice modes + 0.492465 along gauge directions. Read after the run: inside the cluster the charge acts as J/2, which gives 3/2 per quantum and 0 on the J = 0 pair (two-body −3.000000).
- pair_terms_pole, a reported diagnostic was replaced after the first run. The "gauge share" was a maximum over single columns and printed 1.00. It is now summed over generators. No gate changed, and the pole section is identical between the two runs.
- pair_gauss_check, gate 5 was restated twice after output. It was declared "at s = 1", where the rank of Γ in j = 2 drops from 9 to 8 and the routine is invalid, so it became the limit s → 1⁺. A criterion that t_g commute with the frequencies in that limit was removed, because the premise was wrong (the largest |t(ω_M − ω_N)| is 0.34 at s = 1.0002).
- pair_gauss_check, gate 3 failed on the first run (defect 2.7). The degenerate Helike doublet had been picked by overlap ordering. It is now identified by eigenvalue.
- pair_terms_pole, gate 9. The regression is exactly 0 because it reuses the saved T tables and the same solver. It checks bookkeeping only.
- static_log_check. The lowest of the nine sensitivity fits for breathing is 0.25% low (degree 4, s ≥ 0.004), outside 0.2%; the declared primary is inside. Truncation at the smallest s is 4.1e-7 for Helike and 6.5e-6 for breathing; the breathing value is above the 1e-6 used for the kinetic slopes.

Carried from earlier work, still on record:

- Centre force: the original breathing target (−0.994 and −0.966) is missed; the centre derivative gives −1.017.
- One orthogonal log fit of the force is 0.353% off, above the 0.2% tolerance.
- Kinetic log slopes: the truncation gate missed at j = 150 (2.6e-6 against 1e-6) and was met at j = 165 (1.5e-7).

## Open items

- The common normalization. k̄_R and the common part of H are not fixed until stage 2. The window ±Δk_R/2 is a declared sensitivity, not a bound.
- ΔH = +1.45 was supplied and has never been recomputed here. The ν-part of H_u is not separated.
- First order is strained. Z_H is 0.842 and 0.683, and linearizing moves the Helike slow level by 0.028 and 0.128.
- The pair terms are first order and keep only the 1/ν part.
- The squared-charge form and the pole equation differ for Helike's 1/ν part by a factor of about 1.245 in the limit s → 1.
- Tracked by Bee and not addressed in this block: the equilibrium hold, finite κ.
- No dressed-order verdict.

## Before stage 2

The scale condition. Divide the pole equation by γ:

    z² [1/γ + k_u(μ)] = K_u/γ + Σ_u/γ + H_u(μ) + [χ(0) − χ(z)] − z⁴ T_u(z)

With k_u(ε) = k_u^fin + β ln ε and H_u(ε) = H_u^fin + β K_u ln ε, both sides are unchanged under μ → μ′ when 1/γ′ = 1/γ + β ln(μ′²/μ²) and Σ_u/γ is held. So (γ, μ) is one parameter. Declaring g² to be γ/8 at μR = 1 in the ζ scheme of the force fixes k̄ and H̄ as numbers.

Three points to settle first:

- A sign to correct. Two chat messages gave the ζ value as X^fin − ψ(−½)·ℓ_X. The registered convention (`kinetic_formula_checks.py`, check 3) is A + ψ(−½)·B with B = dX/d ln ε, so the ζ value at scale μ is X^fin + ℓ_X·[ψ(−½) − ln μ²], with ψ(−½) = 0.036490. Nothing was computed with the wrong sign.
- The regulator profile of the contact term. The registered C_u(ε) uses the erfc profile, the normalized Γ(1/2, x). Switching to Γ(3/2, x) shifts C by a common +2√t = 3.46 (Bee's earlier note). Only differences have been used so far, so the choice did not matter. For the absolute k̄ it does. The profile has to be derived from the same proper-time functional as E(ε) and checked before the finite part of k means anything.
- The absolute traces of P_u(ε) and C_u(ε) for each direction. The finite-Δk run registered the difference; check what `finite_dk.json` holds before recomputing.

Stage 2 as declared, with the sign corrected:

- Finite parts are the intercepts of degree-5 polynomials in √ε on the whole grid, fitted to H_u(ε) − β K_u ln ε and to k_u(ε) − β ln ε.
- Gate 3: H_C − H_H = +1.45, tolerance 0.005.
- Gate 4: k_C − k_H = +9.311449 on the remainder index sets, tolerance 0.02.
- Gate 5: log coefficient fixed against free, and j = 155 against 165: k̄ within 0.02, H̄ within 0.02·Ω².
- Gate 6: roots invariant when μ, γ and Σ move together, bound 1e-12.

The spectra and slopes of the eight displaced fields used in stage 1 are saved in `stage2_cache/`. With that folder, the static part of stage 2 needs no new sector sums.

## Rerunning

Run from this folder; the scripts import one another.

    python pole_evaluation.py centre_force.json pole_evaluation.json
    python pair_gauss_check.py pair_gauss_check.json
    python pair_terms_pole.py pair_gauss_check.json pole_evaluation.json pair_terms_pole.json
    python kinetic_nu_split.py centre_force.json pole_evaluation.json pair_terms_pole.json kinetic_nu_split.json
    python static_log_check.py centre_force.json static_log_check.json 165 stage2_cache

`static_log_check.py` takes about 15 minutes without the cache and seconds with it. `centre_force.py` needs the Lowest Note code-and-data archive to regenerate `centre_force.json`; the archive is not in this folder, the JSON is.

## Files

`MANIFEST.txt` lists every file with its size and SHA-256.

- This block: `static_log_check`, `kinetic_nu_split`, `pair_terms_pole`, `pair_gauss_check`, `pole_evaluation` (script, log and receipt each).
- Imported or read by them: `fast_blocks.py`, `six_shapes_check.py`, `sourced_log_check`, `centre_force`.
- Earlier runs whose numbers are quoted here: `finite_dk`, `coulomb_j2_split`, `kinetic_formula_checks`, `extractor_calibration`, `centre_shift`.
- `stage2_cache/`: eight `.npz` files, the displaced fields of stage 1.
