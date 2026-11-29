# Registration: certified floors in charges 1 to 6 (Step 4; Six Shapes §10 item 1)

29 November 2026. Written before any computation for this target.

## Target

Reduced SU(2), t = 3, s = 1, colour singlets. At each g² ∈ {0.002, 0.004, 0.03, 0.05, 0.07} and each |m| ∈ {1, …, 6}:

  E_{0,m} > μ*(g),

certified by outward-rounded arithmetic. Here μ* is the certified upper end for E_{1,0} from T8: 5.12221, 5.12196,
5.11796, 5.11395 and 5.11399 respectively. That makes 30 certificates (charge −m is the same as +m by lem:sym).
Together with T8 and the barrier for |m| ≥ 7, they would prove H8 at the five registered couplings, in the reduced
model only.

What is available now:
- The barrier (T7) gives E_{0,m} ≥ (225 + m²)/(30√3), which lies below μ* for |m| ≤ 6. The closest is |m| = 6, at 5.023.
- The harmonic expectations are much higher. The origin well's lowest charge-±2 level is σ + 2u = 5.4848 (margin
  0.36), and its charge-±1 level is σ + 4u = 6.64. Every |m| ≥ 3 is higher still. Nothing at finite g is proved.

## Milestones

- **M0 (scoping, non-certifying; this session).** Floating-point Rayleigh–Ritz upper estimates of E_{0,m} and E_{1,m}
  for m = 0, …, 6 at the five couplings, in a Fock basis centred at the origin and truncated by total quanta N. This
  truncation keeps the colour and circle symmetries exactly, because within each row the oscillator frequencies are
  equal. M0 gives the finite-g margins E_{0,m} − μ* and the gaps E_{1,m} − E_{0,m} that a Lehmann–Goerisch step would
  need. Ritz values are upper bounds, so M0 can show that a margin is *small* but can never certify a floor.
- **M1 (route).** From the M0 margins, choose per charge between two routes:
  - (a) a direct analytic floor that improves the barrier, where the margin is wide;
  - (b) Lehmann–Goerisch with a homotopy from a comparison operator with known spectrum, where the margin is narrow.
  Write that choice into this file before M2.
- **M2 (certification).** Outward-rounded certificates under a registered acceptance rule, with a margin that exceeds
  the enclosure width.

## M0 known-answer gates (must pass before any margin is read)

- **K1. Harmonic limit.** At g = 0 the Ritz levels in each charge equal the origin's harmonic singlet ledger exactly:
  - charge 0: σ, σ + 2u, …;
  - charge ±2: σ + 2u;
  - charge ±1: σ + 4u.
- **K2. Symmetry.** The charge operator has integer spectrum on the truncated space, and the colour Casimir commutes
  with H there to rounding.
- **K3. The vacuum has no perturbative correction** (cor:origin-eigen). The Ritz E_{0,0} at g² = 0.002 equals σ to
  within the truncation error, and does not drift like g².
- **K4. Origin splitting** (thm:origin-split). At small g, the charge-0 two-quantum level moves by about −(16/3)g² and
  the charge-±2 level by about 0.
- **K5. Convergence.** Each reported value changes by less than 10⁻³ between N and N − 2, or it is reported as not
  converged.

## Scope

M0 sees only states localized near the origin. The winding-one well's states, such as E_{1,0} ≈ σ + ω_C, are not
represented. For charges ≠ 0 the origin's states are the lowest in the harmonic ledger, but M0 does not prove that. No
M0 number is a bound on the true E_{0,m}.

## Post-registration result: 29 November 2026

Step 4 and the registered reduced H8 ordering are closed (`docs/research/h8-registered-closure-2026-11-29.md` on branch `feat/charge-six-geometric-floor`).
Direct geometric form bounds supplied the 30 comparisons, without
the proposed Ritz scoping run or homotopy. The final replay includes
both signs for every magnitude 1 through 6 and the published uniform
charge tail. No claim is made for couplings between the controls,
for the sourced switch, or for the dressed physical theory.

### What happened to M0

I started the M0 scoping run before the geometric floors landed, and stopped it once they had closed the target,
since nothing in M1 or M2 was waiting on it any longer. It completed the N = 8 basis at every registered coupling and
was partway through N = 10 when I stopped it. Gate K5 compares N against N − 2, so it was never evaluated, and the
run wrote no receipt. No M0 number is reported or used anywhere, and the closure above does not depend on it. The
symmetry check K2 held on both bases it built, with the colour Casimir and L² commuting with H to below 10⁻¹². That
is a property of the truncation, not a margin.
