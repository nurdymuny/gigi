# What the spin-memory note implies, and what the first study tested

28 December 2026 | **CHECKED:** no error found in the note's mathematics | **EXPLORATORY:** the new constants were computed after the first study and are not registered | GIGI

[Note](../papers/celestial-memory/memory-note.pdf)
| [First registration](celestial-memory-registration-2026-12-28.md)
| [First results](celestial-memory-results-2026-12-28.md)
| [Checks script](../../scripts/celestial_memory_checks.py)
| [Receipt](../../research/celestial-memory-checks-20261228/)
| [Next registration](celestial-minimax-registration-2026-12-28.md)

I re-derived every displayed equation in the note and recomputed its constants, independently of the
study code. Nothing failed. This note lists the corrections for the next version, five consequences
the note does not yet state, a gap for physical sources, and what the first study did and did not test.

## Checked

- The Mellin–Plancherel identity on Δ = 1 + iν. The regulated δ′ identity (2), with moments 0 and −1.
  The bookkeeping behind (3): 2 · ½ · (−2π)(−2π)/3 = 4π²/3.
- The chart identities, 𝒦Y_ψ = ℬ[ψ] and the boxed (5). The rim limit, with Jn the positive tangent.
  PSZ (4.5) has divisor 2πL, as cited.
- Both divergence identities. The aperture cost ½⟨ψ, L(L−2)ψ⟩, which gives ‖ℬ[P₂]‖² = 48π/5 three ways.
  The circulation 12π sin²θ cos θ.
- For the packets: e^{−Tω}, Γ(Δ)T^{−Δ}, norm 1/(2T), memory one, and non-closability.
- ⟨f_s, f_t⟩ = (s+t)^{−2}. The raw sine, with T times it tending to one. The lifted limit 2λ/√(1+4λ²).
- K² = (36 log 3 − 48 log 2)/π², by two integrations by parts and Frullani, and by quadrature.
  The Mellin pairing equals the direct window to 15 digits.
- U\* and E\* against direct minimization. The two-point lower bound. The kernel (13), its value
  4U log 2/π at zero and its zeros.

## Corrections for the next version

1. **Lines 96–100.** In [3, (4.26), (4.34)] the generator of h^G_{0,−2} is Ȳ^z, with
   C̄⁰_zz = −u D_z³Ȳ^z = 2πu δ²(z−w). Their unbarred D_z³Y^z belongs to the shadow Goldstone and
   equals −1/(z−w)⁴. I will write Ȳ, or say that I rename it.
2. **The measure.** dΩ = γ_{zz̄} d²z holds with d²z = 2 dx dy, the convention behind ∂_z̄(1/z) = 2πδ²(z).
   Neither [2] nor [3] states it.
3. **[2, (5.47)].** It displays 1/(16πG) and then says it reinstated 1/(32πG). These agree once (5.43)
   and (5.46) combine, since the two terms give 2u. My P_Y is fixed by its integral; I will say so.
4. **[1, n. 21].** It says large diffeomorphisms generally have nonzero products and are kept as
   nontrivial elements of the solution space. My "can have" undersells them.
5. **The abstract.** It should say "a lower bound of the same order". The constants differ by about 2.5
   at p = 1 (below).

## Five consequences the note does not yet state

**The rate is a three-lines exponent.** The spin memory is the residue at the conformally soft pole:
Res_{Δ=0} 𝓜f = f(0) = ∫c du.
- The radiative data lie on Re Δ = 1, with error ε.
- The tail class (11) gives moments below order p. So 𝓜f continues meromorphically to Re Δ > −p,
  with size of order M there.
- Seen from Δ = 0, the principal series has harmonic measure p/(p+1) in the strip −p < Re Δ < 1.
  That is the exponent in (12).

The two proved bounds remain the rigorous content; this explains why they meet.

The same picture predicts the next soft functional. The residue at Δ = −1 is f′(0) = i∫u c du, the
first shear moment. The second news moment ∫u²N du = −2∫uC du measures it. Its exponent should be
(p−1)/(p+1), and it needs p > 1. Both ends hold by scaling:
- The two-point construction with an odd profile gives that power from below.
- From above, the plain odd window ∫_{−U}^{U} u c du needs no subtraction, because an odd weight has no
  response at zero frequency. Its noise price is exactly U²‖δf‖/π, since ∫_0^∞ j₁(x)²/x dx = ¼.
  Its bias is at most p M U^{1−p}/(p−1).

Each step to the left of the principal series costs one unit of tail decay.

**Compensation is forced.** Take a weight W with ∫(1+|u|)|W| du finite. It defines a bounded reading
on the radiative space only if ∫W = 0; otherwise |ŵ(0)|² ∫dω/ω diverges. So every stable reading of
the even part is compensated, and α + 2β = 0 in (9) is the stability condition itself.

**The bracket on the constant.** For W_r = (r I_U − I_{rU})/(r−1) the bias constant is r/(r−1), and

$$
K(r)^2=\frac{2r}{\pi^2(r-1)^2}\Big[(r+1)^2\log(r+1)-(r-1)^2\log(r-1)-2r\log 4r\Big].
$$

- At r = 2 this is (10).
- K is smallest at r = 1.7307, where it is 0.79453. So r = 2 is within 0.4% on noise alone.
- The total error constant is (p+1)(r/(r−1))^{1/(p+1)}(K/p)^{p/(p+1)}. It is smallest at
  r\* = 15.0, 7.74, 4.55 and 3.57 for p = ½, 1, 2 and 3. There r = 2 is 39%, 21%, 9.2% and 4.9% above it.
- For the lower bound, the best compactly supported two-point profile is the Wigner semicircle
  (2/π)√(1−u²). It solves (−Δ)^{1/2}φ = const on (−1, 1), and 4∫J₁²/ω = 2 gives k² = 2 exactly.
- At p = 1 the minimax constant therefore lies in [0.841, 2.08], times M^{1/2}ε^{1/2}.

Optimal recovery says the exact value is the modulus of continuity, and that a linear reading attains
it [11, 12]. Its computation is [registered separately](celestial-minimax-registration-2026-12-28.md).

**The norm is the quantum one.** Up to the constant fixed by ħ and G, the radiative norm is the
one-graviton norm. Coherent states with profiles f₁ and f₂ have overlap of modulus exp(−½‖f₁ − f₂‖²).
- So the packets c_T approach the vacuum in fidelity while their spin memory stays one. Memory of any
  size can be carried by arbitrarily few gravitons.
- That is the reason for this error metric. Vacuum noise, which is white in exactly this norm, gives ε
  a floor.
- For Gaussian noise the minimax rate is the same up to constants [12].

**The packets are the Goldilocks regulator.** By (2), c_T = T/(π(u²+T²)) is exactly the
±iη-regulated memory shear of [3] at η = T.
- One family runs from their memory mode (T → 0, norm → ∞) to my blind direction (T → ∞, norm → 0).
- [3] fixes the order of limits by taking the conformally soft limit last. For c₁ − c_T the two orders
  give zero and one. The tail class with U\* replaces that prescription by declared information and a rate.
- P_Y is a linear functional of the shear. So the renormalization and boundary-term choice in [2, 3]
  enters only when I call the reading a charge, never in the measurement statements.

## A gap for physical sources

Compact binaries do not satisfy (11). In Nichols's post-Newtonian calculation [5], the spin memory sits
mainly in the (3, 0) mode.
- Its rate scales as x^{7/2} ∝ (t_c − u)^{−7/8}, like the angular-momentum flux.
- The accumulated memory grows like x^{−1/2} toward the past. A binary formed at infinite separation
  would give a divergent spin memory.
- So ∫|c| into the past grows like U^{1/8}, and no p > 0 applies.

The physical version is a one-sided target ∫_{u₀}^∞ c, with the start time inside the record and
compensation only on the late side. After ringdown the tail is exponential, so there the error
approaches order ε log(1/ε).

## What the first study tested

Both registered endpoints in [the results](celestial-memory-results-2026-12-28.md) are closed-form
identities, so they could have failed only through an implementation error.
- Part A located the zeros of the elementary function r(1 − r^{−iν})/((1 − iν)(r − 1)). The 162
  detections are its 27 zeros, found six times each.
- Part B's planes are Gram identities. TRACK_MODE received 2I − P, whose lowest eigenspace is the plane
  itself.

I record the study as a calibration. It certifies the quadrature, the search and the native verb
against an SVD to 4e−13. It is not evidence about radiation.

The lifted sine 0.894 = 2/√5 is set by λ = 1, as Section 5 of the note says. The scale-free statement
is that the radiation sine falls like 1/T while ‖A_V − A_{V_T}‖ = 2.

## Complementary ratios are a tuning problem

One reading W_{r,U} is a single number, and its kernel zeros hide nothing. They matter for the family
over U. As a function of log U, W_{r,U}/U is the Fourier transform of the conjugate of G_r(ν) times
𝓜(Re f)(1 + iν). So scanning U at a fixed ratio is a dilation-invariant deconvolution. It sees only
the even part of c, and it is blind at 2πn/log r.

Ratios 2 and 3 share no zero. But their joint kernel s(ν) = √(|1−2^{−iν}|² + |1−3^{−iν}|²) nearly
vanishes where 3^n ≈ 2^m. These are the intervals of Pythagorean tuning:

| near-coincidence | ν | minimum of s |
|---|---:|---:|
| fourth 4/3 | 10.86 | 1.32 |
| whole tone 9/8 | 17.43 | 0.565 |
| limma 256/243 | 45.63 | 0.252 |
| Pythagorean comma 3¹²/2¹⁹ | 108.70 | 0.0655 |
| 3⁴¹/2⁶⁵ | 371.72 | 0.0554 |
| Mercator's comma 3⁵³/2⁸⁴ | 480.42 | 0.0101 |
| 3³⁰⁶/2⁴⁸⁵ | 2773.81 | 0.00494 |

Each minimum was found by scanning the whole gap between the nearby zeros of the two kernels.

- To leading order the depth is 2π|log(3^n/2^m)|/√(log²2 + log²3).
- The limma lies inside the band I scanned.
- Baker's theorem on linear forms in logarithms keeps the decay polynomial, and the kernel itself falls
  like ν^{−3/2}.

So how much two observers recover together is a conditioning question with a definite answer, and the
commas mark where it is worst.

## References added to the note's list

- [11] C. A. Micchelli and T. J. Rivlin, *A survey of optimal recovery* (1977).
- [12] D. L. Donoho, *Statistical estimation and optimal recovery*, Ann. Statist. 22 (1994).
- [13] É. É. Flanagan and D. A. Nichols, *Conserved charges of the extended Bondi-Metzner-Sachs algebra*,
  [arXiv:1510.03386](https://arxiv.org/abs/1510.03386). Superspin charges and ordinary spin memory.
- [14] D. A. Nichols, *Center-of-mass angular momentum and memory effect in asymptotically flat
  spacetimes*, [arXiv:1807.08767](https://arxiv.org/abs/1807.08767). The observable behind my electric control.
- [15] G. Compère, A. Fiorucci and R. Ruzziconi, *Superboost transitions, refraction memory and
  super-Lorentz charge algebra*, [arXiv:1810.00377](https://arxiv.org/abs/1810.00377). The
  renormalization that [2] follows.

## Replay

`python -I -B scripts/celestial_memory_checks.py`, with mpmath, reproduces
[the receipt](../../research/celestial-memory-checks-20261228/checks.txt). Its sections are numbered:
- 1–6 re-derive numbers in the note;
- 7–12 compute the new constants and the known controls for the next study.
