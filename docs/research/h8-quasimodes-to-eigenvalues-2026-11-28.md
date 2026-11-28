# From quasimodes to eigenvalues at the unsourced end

28 November 2026. **Status: deduction [D], now Corollary cor:origin-eigen of *The Six Shapes of the Small Room* (§7), in the reduced SU(2) model at t = 3, s = 1, for all sufficiently small g.**
It uses only results already proved:
- the orbit-well count (S) at s = 1 (*The Six Shapes of the Small Room*, Appendix C, Theorem thm:orbit-count);
- the origin-splitting quasimodes (§7 there; `h8-origin-splitting-proof-2026-11-27.md`);
- the vacuum floor and its exponentially small upper gap (§3 there; H8 note, Step 4(a)).

## The question it answers

The 28 November referee report kept the origin result at "quasimode strength". A quasimode shows there is spectrum
nearby. It does not say which eigenvalue that spectrum is, or that the eigenvalue is flat. Counting is what was missing,
and (S) now supplies it.

## Statement

Write E_{n,m} for the n-th eigenvalue (zero-based) in signed charge m of the colour-singlet reduced operator at t = 3,
s = 1, and u = 1/√3. For all sufficiently small g > 0:
1. E_{0,0} − 3S/2 = O(e^{−c/g²}) (the vacuum);
2. E_{1,0} − E_{0,0} → ω_C = ½(√11 − √3) = 0.7923 (the other well's ground state);
3. **E_{2,0} − E_{0,0} = 2u − (16/3)g² + O(g³)** (the origin's breathing level, as an eigenvalue);
4. **E_{0,±2} − E_{0,0} = 2u + O(e^{−c/g²})** (Helike's level, as an eigenvalue: flat to all orders).

Hence, for all sufficiently small g > 0,

  E_{1,0} < E_{2,0} < E_{0,±2}.

The second *and* third charge-0 levels both lie strictly below Helike's.

## Proof

**The limit spectrum** (enumerated in exact harmonic numbers; offsets above 3S/2). From the two wells, the origin and
the orbit of q_MC (offset ω_C), all levels below 2.2 are:
- charge 0: 0, 0.7923, 1.1547 (= 2u), 1.5846 (= 2ω_C), each simple;
- charge ±2: 1.1547 (= 2u), 1.947 (= ω_C + 2u);
- charge ±1: none.

The origin's two-quantum singlets in rows 2 and 3 span q₂·q₂, q₃·q₃ and q₂·q₃. They give exactly one charge-0
state, |q₂|² + |q₃|², and one state in each of charges ±2.

**Counting.** By (S) at s = 1, for thresholds outside the limit spectrum, the number of eigenvalues below each threshold
equals the oscillator count for small g. Take thresholds 3S/2 + 0.95 and 3S/2 + 1.4 in charge 0: there are 2 and 3
eigenvalues below them. So exactly one eigenvalue, E_{2,0}, lies in [3S/2 + 0.95, 3S/2 + 1.4). Take thresholds
3S/2 + 1.0 and 3S/2 + 1.5 in charge +2: there are 0 and 1 below them. So exactly one, E_{0,+2}, lies in between.
Charge −2 is the same, by the half-turn symmetry.

**Pinning.** For a self-adjoint operator, a normalized ψ with ‖(H − μ)ψ‖ ≤ ε forces spectrum in [μ − ε, μ + ε].
- The charge-0 quasimode of §7 has centre μ₀ = 3S/2 + 2u − (16/3)g² and residual ε₀ = O(g³), and it lies in the
  colour-singlet, charge-0 space.
- The charge-+2 quasimode has centre 3S/2 + 2u and residual O(e^{−c/g²}).

For small g, each interval [μ − ε, μ + ε] sits inside the window that holds exactly one eigenvalue. So that eigenvalue
lies within ε of μ. This gives items 3 and 4 with E_{0,0} replaced by 3S/2.

**The vacuum.** The cut-off state χe^{−W} (φ = 1) has residual O(e^{−c/g²}), because L annihilates constants. Its
centre 3S/2 lies in the window of E_{0,0}, which holds exactly one eigenvalue. Hence E_{0,0} = 3S/2 + O(e^{−c/g²}).
Together with the strict floor E_{0,0} > 3S/2, this shows that the vacuum energy has no perturbative correction at any
order. Subtracting E_{0,0} changes items 3 and 4 only by an
exponentially small amount. Item 2 is (S) directly.

**The ordering.** ω_C = 0.7923 < 2u − (16/3)g² + O(g³) < 2u + O(e^{−c/g²}) for small g > 0. The second inequality
holds because (16/3)g² dominates both error terms. ∎

## What this does not give
- **No explicit threshold in g,** and nothing at the registered couplings. Those need certified bounds (Step 3 is
  certified; the Step 4 floors are not).
- **Other t and other groups.** The count (S) is proved here only for SU(2) at t = 3. The isolation check above is
  specific to t = 3. The origin splitting itself holds for every t > 1 and every group.
- **The physical theory,** which needs H2b.

## In plain words
My counting theorem turned two "there is a level near here" statements into "this is the level, and here is its
energy". Helike's level is now known to stay exactly put to every order as an eigenvalue. The breathing level is known
to drop by 16g²/3. In the small room with no sources, two breathing levels sit below Helike, not just one.
