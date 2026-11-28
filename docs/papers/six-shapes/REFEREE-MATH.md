# Mathematical referee report: The Six Shapes of the Small Room

28 November 2026. I read this as a skeptical referee. I checked every theorem against the source notes
(H8-s1-carrier, the 27 Nov h8-* proof notes, h7-cubic-quartic, H7-closure/referee, H8-step3-closure/certified/
audit/referee, the origin Fock check, By Enough) and against CLOSED-SET.md. I re-derived the key steps by hand and
ran independent checks: sympy for the sourced Hessian, and numpy with finite differences for su(3), sharing no code with
the repo scripts. Other agents were editing the section files at the same time, so every edit below is a small
string replacement made on the current text. The paper still compiles cleanly (pdflatex, temp output dir).

**Verdict: sound, with one formula error, one false side claim and several standing/wording overstatements, all
fixed. No main theorem changes.**

## 1. What I re-derived

| Item | Check | Result |
|---|---|---|
| (T1) V = ½\|∇W\|², ΔW = nS, factorization, W = CS/(2√t g²) | by hand: curvature, the CS integrand = −2W·vol, W(q_MC) = 1/(2√t g²) | correct |
| Theorem A constant 27S⁴c⁴/(32g²) | (2z−3)²(4z²+4z+3)/32 = ½z⁴−z³+27/32 | correct |
| Strict floor | kernel lemma, open cone where e^{−2W} ≥ 1, use of compact resolvent | correct |
| Prop. MC line (iii), (iv) | sympy: gradient at q_bg is 0; V(q_bg) = −(t+2)s³(s−1)/(2g²t) | correct |
| (T2) Hess W = D(1−L)D, 1−L = 1+S·J, inertia per spin | by hand; su(3) standard embedding, finite-difference Hessian at t=3: spectrum {−ω_C, 0⁷, 1/√3², √3/2⁴, 2/√3², √3, (2t+1)/(2√t)⁴, √t+1/√t², μ₊}, Off = ω_C to 1e−11 | correct |
| Step 3 bound Σ j(j+1)(2j+1)/3 ≤ n(n²−1)/12 | by hand | correct |
| (T3) blocks at q_MC, eigenvectors, charges, table values | by hand: cof linearization, kernels (m̂_k,−m̂_c), 2×2 block | correct |
| ω_C < ω_H, ω_C < √2 < μ₊, ratio | by hand | correct |
| Offset e₀(q_MC) − e₀(0) = ω_C | tr J = 3S; ½Σ\|μ\| = 3S/2 + \|μ₋\| | correct |
| (T4) planar flow, Jacobian at (u,1), λ₊ = ω_C, invariance of Q, decay | by hand | correct |
| Action d = 1/(2√t), straight excess | 36(A²−d²) = (1+2u²)(u²+2)−9u² = 2(u²−1)² ⇒ (1−1/t)²/18; t=3: √35/18 | correct |
| Transport: W_g(Jp) = I W₁(p), ∇W_g(Jp) = J∇W₁(p), action I u/2 | by hand | correct |
| (T5) conjugation identity, L₁P± = 0 (cofactor annihilation), φ₁ = 4C/√t | by hand | correct |
| e₂ = −2κ_ad(1+1/t) | Gaussian conditioning: ⟨r,‖∇C‖²⟩ = κ(σ₃²+σ₁²)‖r‖², σ₃² = √t/2, σ₁² = 1/(2√t); κ_ad(su(3)) = 3 numerically; the Fock receipt gives −4(1+1/t) at t = 1.5, 2, 3, 5 | correct |
| (T6) M_s, ω_H(s)², ω₁(s)², kernel | sympy, all nine eigenpairs | correct |
| det(M_s − ω_H²) identity | sympy | **wrong by a factor t (fixed, see F1)** |
| s₀*(3) = (5√33−15)/12 = 1.1435678; d(ω_C−ω_H)/ds = 2.569240 | numerical | correct |
| (b) the sign of f on [1, s₀*) and (s₀*, 5/4); values at s = 1.15 (1.106657, 2.677744, 1.090107, 2.429678) | numerical | correct |
| (T7) completed-square identity, sharpness, ruler, floor | by hand; su(3) random q, residual ~1e−14 | correct |
| Floor minimization (A),(B) ⇒ σ + m²/(4tσ), branch |m|/√t | by hand; F_m monotone, so \|m\| ≥ 16 is also covered | correct |
| (T8) min–max lemma; e^TΩe rational certificate; M₁₁, K₁₁/M₁₁ = 3S/2 + 15g²/4 | by hand (squaring gives ω_C < 0.8 ⟺ √3 > 1.7) | correct |
| Certified table vs receipt notes | H8-step3-certified.md, audit table | matches (μ* = 5.12221 … 5.11399; det lower ends) |
| Euler-angle reduction | by hand (circle conjugation, reflection, R₁(π)) | correct |

## 2. Fixes made (minimal edits)

- **F1 (s8, eq. switch-secular; a real error).** The paper had t·det(M_s − ω_H(s)²) = 4s²(t−1)(2ts² + t(t+2)s − (t+2)²).
  The correct prefactor is **t²**. Check at t=3, s=1: det = −32/9 and the right side is −32. The zeros and signs are
  unchanged, so s₀* and (b) stand.
- **F2 (s8, false claim).** The paper said M_s is positive definite on the whole window 0 < s < (t+2)/(t+1). That is
  false for 0 < s < s₋ (s₋ = 0.7846 at t=3, where det M_s < 0; at s = 0.5 the eigenvalues are −0.41 and 3.41). The
  claim now reads: positive definite for s₋ < s < (t+2)/(t+1), in particular for s ≥ 1. I added that q_bg is a saddle
  below s₋, and that ω_C(s) is defined as a square root only where the eigenvalue is positive. Nothing downstream used
  s < 1.
- **F3 (s8, Lemma switch-hessian).** "The colour directions span the kernel" now carries its condition: it holds when
  det M_s, ω_H(s)² and ω₁(s)² are nonzero (true for 1 ≤ s < (t+2)/(t+1)). Before, it was asserted for all s > 0.
- **F4 (s1, T4).** "*The* inward unstable gradient line ..." implied a uniqueness the proof does not give (Prop.
  path-line is existence inside the invariant plane). It now reads "a negative-gradient line leaves q_MC along the
  competitor inside the invariant plane". I also changed "length I/(2√t)" to "action".
  (T5's standing had already been corrected by another editor: counting needs (S).)
- **F5 (s4, Step 10).** The bound "every charged level at the origin ≥ 1/√t + min(√t, 1/√t)" did not follow from
  "three or more quanta cost ≥ 3 min" when t < ½. I added the missing reason: a charged singlet has at least two quanta,
  at least one of them in rows 2–3.
- **F6 (s4, remark after Cor. B).** "Charged threshold of at least 2/√3" was proved only at the origin. It now says
  2/√3 at the origin, and charged levels strictly above ω_C at the other wells. (The stronger statement is true at
  t = 3, as ω_C + 1/√3 by Ostrowski applied to D(1−L)D, but the paper does not prove it.)
- **F7 (s7, lead sentence).** "The charge-0 level below it moves down by exactly 2κ(1+1/t)g²" now reads "the
  charge-0 level that shares its harmonic energy moves down by 2κ(1+1/t)g² + O(g³)". I added that these are
  quasimode statements.
- **F8 (s7, Theorem origin-split).** The ordering clause also needs e^{−c/g²} < κ(1+1/t)g². I added "after shrinking
  g₁", and restated the clause as an ordering of the spectral points found, not of the two centres.
- **F9 (s9, lead).** The charge floor σ + m²/(4tσ) was stated without its range. I added |m| ≤ 2√tσ, with |m|/√t
  beyond.
- **F10 (s10, item 4).** "Under (S) on compact s-intervals every switch lies near s₀*" was stated as a consequence.
  It is now conditional on a uniform (S) *and* a uniform analogue of (M), as in Remark switch-notclaimed, and marked
  not proved.
- **F11 (s10, "Also open").** "Competitor identified as the carrier for t ≥ 1/3" now reads: the limiting gap equals
  ω_C for t ≥ 1/3, and the result concerns eigenvalues, not localization (cf. Remark vacua-not (3)).
- **F12 (abstract).** I added "for stretch above one" to the origin splitting. I changed the switch to need the
  semiclassical input *and* the minimum-set input (M); before, the abstract named only one input.

## 3. Standings: consistent with CLOSED-SET

- T1: [P]. For g ≠ su(2) it rests on Austing–Wheater (2.2), as register line 9 / the h7 note says. ✓
- T2: Theorem A [D]; Corollary B [Cd on (S)], with the t ≥ 1/3 caveat. ✓ (matches the H7 referee).
- T3, T4: [P], reduced model, s = 1. The global orbit argument is not formalized, and the paper says so. ✓
- T5: quasimodes [P]. Counting and assignment to a well are not proved (the source note: "Not closed: counting"). ✓ after F7/F8.
- T6: harmonic part [P]. Finite-g part conditional on (S), (S at s = 1.15), (M); no g₀; no uniqueness. ✓
- T7: [P]. T8: computer-assisted, audited, five couplings only, upper bound only. ✓
- H8 at the registered couplings is open (charges 1–6). H2b is not addressed. Reduced-model scope is stated in every
  section. ✓

## 4. Remaining concerns (not fixed; for the author)

1. **Placeholder citations** (`NEEDED:jacobson…`, `NEEDED:horn-johnson…`, `NEEDED:brendle…`, `NEEDED:isserlis…`,
   `NEEDED:conrad-landesman…`, Gross–Wilczek/Politzer, Humphreys/Knapp) are still unresolved in the log. The H7 referee
   verified Whitehead via MIT 18.745 Lec. 18 Thm 18.4. Jacobson's page itself was not seen.
2. **(S) is the main load-bearing input.** It is used by T2 Cor. B, T5 counting and T6. Helffer–Sjöstrand VI is
   cited as a partial precedent only. Stating (S) once, precisely, in the slice form, with the K-invariance and the
   charge action (Step 9), would let a reader judge it. The current statement is adequate but informal about "the
   k-th element of the union".
3. **Remark switch-endpoints** says the charge-0 sector "has an avoided crossing" near ε ≈ 0.95g². That is a
   heuristic at leading harmonic order, not proved. It is harmless because the proof does not use it, but it could be
   worded "is expected to have".
4. **Remark upper (s3)** sketches a claim of no perturbative correction to the vacuum energy at any order. It is
   correctly labelled "outlined, not written in full". Consider moving it to Section 10 or dropping it, since a referee
   will ask for the mountain-pass/basin boundedness argument.
5. **Remark helike** relies on By Enough's convention (long axis = frame 3 there, frame 1 here). The translation of
   the twist (θ²+iθ³)⊗(e₂+ie₃) → E₂₂−E₃₃, E₂₃+E₃₂ is correct. Note that By Enough's eigenvalue formula concerns the
   full Hessian at a different background; the paper rightly declines to compare eigenvalues.
6. **Small numerical rounding.** The s5 check sum ½(…) = 5.122414, which rounds to 5.12241. ✓ The audit table lists
   lower ends 5.117809/5.113690 against 5.117808/5.113689 in the paper (the paper follows the certified note). This is
   immaterial.
7. **E_{1,0} (paper, 0-indexed) = E_{2,0} (register and notes, 1-indexed).** The paper is internally consistent, but
   anyone comparing it with CLOSED-SET should be warned (Appendix B could say so).
