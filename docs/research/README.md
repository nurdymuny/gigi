# Research Notes

These are my research notes: every result, test, correction and open question from this work, in the order I found
them. Each note says what kind of claim it makes:
- **PROVED / CERTIFIED / COMPUTED** for mathematics;
- **INCIDENCE / STRUCTURAL / RESONANCE / FELT** for bridges between ideas.

Tests were **pre-registered** before they were run, and the registration and the results are kept as separate notes,
so you can see what I predicted before I looked.

- **Receipts** (the scripts' raw outputs) live in [`research/`](../../research/README.md), in dated folders.
- **Papers** live in [`docs/papers/`](../papers/).
- **The scripts** live in [`scripts/`](../../scripts/).

The notes are grouped below by thread, and dated within each thread. File names keep their dates, and published
papers cite some of these paths, so files are never renamed or moved.

**Live status of today's runs:** [STATUS-live.md](STATUS-live.md)

## 14 December 2026: the lattice bridge

| note | what it is |
| --- | --- |
| [A lattice that has to earn the smooth answer: gauntlet A](lattice-gauntlet-A-2026-12-14.md) | Research note with a draft spec. In plain words, why a lattice has to pass the smooth theory's test before I trust it on Berger spheres, and why I am doing this now. Proved before computing: the left symmetry of the whole family and the right symmetry at t = 1; sectors split by right spin, with the twist at the top and gauge-blind; the breathing mode 4 − 24s(1 − s) is the round-sphere floor, not Helike; the 600-cell's exact symmetry content (298 gauge-blind directions) and its exact breathing curve. Gates G0–G5 registered; Amendment 1 (after review, before computing): rooms are not modes (the twist is identified by overlap), the flat calibration is a benchmark, the s ↔ 1 − s mirror proved; the measurement is next |
| [Gauntlet A: results](lattice-gauntlet-A-results-2026-12-14.md) | The 600-cell earned the smooth answer: every control passes; the floor is the breathing mode in 1 ⊠ 1 with the predicted signs (G1 pass); Helike is identified by overlap (squared cosine ≥ 0.99996) in her own room, rising like 4 + 12s within 3–6% (G2′ pass); 123 of 123 between-class orderings agree (benchmark). Correction: Square 3's "lattice Helike" floor is the breathing mode |
| [Naming the lattice's modes: registration](lattice-bridge-identification-prereg-2026-12-14.md) | The identification bridge beyond sector 0, registered before computing: the transport convention forced by the lattice, the Duhamel map X_e = ∫ Ad(e^{τsY}) B(τ) dτ for fields that vary along a link, equivariance, overlaps in the multiplicity space; predictions I0–I3 (every low cluster named; order inside 3 ⊠ 3 and 4s ⊠ 4s) |
| [Naming the lattice's modes: results](lattice-bridge-identification-results-2026-12-14.md) | Every low smooth mode named by overlap on the 600-cell (I0 controls pass; I1 pass, smallest overlap 0.99992, 26/26 informative cases; I2 pass 4/4). Exploratory: the two smooth (2,1) modes cross at s = 1/2 (gap linear, slope 20.656); the lattice opens the crossing into an avoided crossing 0.03637 wide |
| [What keeps the crossing: the slice Hessian commutes with the curl](lattice-bridge-curl-crossing-2026-12-14.md) | Exploratory, then proved: on the round sphere, for every s, the Coulomb-slice Yang–Mills Hessian at A = sθ commutes with the slice-compressed curl *D_A (reduced to the r = j/2 blocks, then one polynomial identity). The curl labels the two (2,1) branches; the mirror flips it, which forces the crossing at s = 1/2. The 600-cell keeps the mirror but not the curl, so its crossing opens. Second literature read: the commutation is a one-line consequence of van Baal and Hari Dass (1992, eq. 24, after 't Hooft 1976): the background-gauge operator is the Casimirs plus 2(2s-1) times the curl. No priority claimed for the theorem |
| [Stage B: does the lattice converge? (registration)](lattice-stageB-registration-draft-2026-12-14.md) | Approved 15 December as a two-level pilot with Amendment 1 (weak link a control; eigenproblem fixed in the M1 inner product; B2: errors fall 2.06x by the longest link at 18 of 23; B3: the s = 1/2 split falls from 0.040 to 0.020 or less). Original draft: The ladder: the 600-cell and its symmetric refinement (1,440 points, 12,240 links, built and checked); geometric (circumcentric) weights so eigenvalues come out absolute; predictions B0–B4 (controls, naming, errors fall at least 2.5× at 30 of 40 points, the s = 1/2 gap closes, reported risks) |
| [Stage B pilot: results](lattice-stageB-pilot-results-2026-12-15.md) | The finer lattice earned the registered improvement: all controls pass (both stop-gates included); every low mode named on level 1; errors fell 5.29x to 59.14x (median 6.63x; target 2.06x), 23 of 23 with correct matching (the script's dictionary bug gave 21); the s = 1/2 gap fell from 0.0402 to 0.0074. Absolute units, nothing fitted. Not a convergence rate |
| [Stage D, square 1: certifying the midpoint doublet (registration)](lattice-stageD-square1-registration-2026-12-15.md) | One block on one mesh (level 1, s = 1/2, 3 ⊠ 3), registered before any certificate. Certify separately the split (0.0074) and the centre error (0.055) of the lattice doublet against the exact double level 6, the mirror parities, the count by bordered inertia (no hidden lower copy), and the angle to the transported smooth subspace, carrying mesh and assembly rounding. Says what level 2 is for |
| [Stage D, square 1: the midpoint doublet on one mesh (results)](lattice-stageD-square1-results-2026-12-15.md) | Parities (+1 below, -1 above), counts (0 below 6; 18 below 40 and 79) and the angle (sin <= 0.00946) certified; centre error 0.05508984-0.05508995 and split 0.00738738-0.00738761, both certified positive, but widths 1.1e-7 and 2.2e-7 miss the registered 1e-8 (the certificate's own arithmetic, not the mesh). Unregistered finding: on level 1 the s = 1/2 background is not a lattice critical point (one mirror-even invariant direction; doublet-gauge coupling 3% of the split). Approximation is the obstacle; fix the background before level 2. Deviations disclosed |
| [Stage D, square 1b: the relaxed background on level 1 (registration)](lattice-stageD-square1b-registration-2026-12-15.md) | Registered before computing the relaxed point. Gate 1: certify a full critical point (the symmetry-fixed space is one-dimensional, the curve stays in it, a unique bracketed root; symmetric criticality). Gate 2: re-certify the same doublet there (parities by counting, counts, overlap) and enclose the changes in centre and split, carrying the bracket. Gate 3: thresholds 0.0055 and 0.00074 decide whether the restricted midpoint stays a benchmark. Level 2 compares like with like |
| [Stage D, square 1b: the relaxed background on level 1 (results)](lattice-stageD-square1b-results-2026-12-15.md) | All gates pass. A full critical point is certified (fixed space one-dimensional: 6 invariant directions, mirror trace -4; unique root t* = 3.395949e-4 +- 2e-12). The same doublet there (parities +1/-1 by counting, counts 0/18/18, overlap <= 0.0097). Relaxing moves the centre error by 0.9-3.0e-6 and the split by 0.4-4.6e-6, under 0.06% of either error and far below the thresholds: the restricted midpoint remains a fixed-slice benchmark. Gauge coupling 2.4e-4 -> 3.5e-14 at the critical point |
| [Stage D, level 2: restricted to restricted (registration)](lattice-stageD-level2-registration-2026-12-15.md) | Approved 15 December with Amendment 1. Level 2 = level 1 plus its link midpoints (geometry-only amendment: stage B's rule is degenerate on level 2; the scheme is unchanged; two fixed meshes, not a rate). One midpoint run, 3x3 block, prescribed field, no relaxation. Identify first: overlap <= 0.02, one line of each parity (order free), N(5) = 0 and N(7) = 2 in the reduced block; the 392-to-340 reduction is a level-2 control. Score |c| and d against level 1's certified lower bounds (halving as a stronger target). Absolute gradient and coupling reported with their ratio; no ratio trigger |
| [Stage D, level 2: restricted to restricted (results)](lattice-stageD-level2-results-2026-12-15.md) | All registered gates pass. Reduction controls hold (~1e-14; 52 independent constraints); the pair is identified first (overlap <= 0.0022, one line of each parity, N(5) = 0, N(7) = 2). The centre error falls from 0.0551 to [0.0097566, 0.0097578] (at least 5.64x) and the split from 0.0074 to [0.0017691, 0.0017713] (at least 4.17x); both halving targets met. Two fixed meshes, prescribed field, not a rate. Gradient 0.222 -> 0.136, but the coupling stays 2.4e-4, now 13.8% of the split: relaxation at level 2 must be measured before any physical-spectrum claim |
| [Stage D, level 2b: relaxing the background on level 2 (registration)](lattice-stageD-level2b-registration-2026-12-15.md) | Registered before the count, the solve or any relaxed spectrum. Gate 1: count the directions that can move (mirror-even invariant link fields minus the rank of the gauge map on mirror-even invariant gauge fields); it decides scalar bracket versus a local interval root certificate in a gauge-fixed chart. Gate 2: one nearby stationary point (a saddle), with full stationarity by chart + gauge coverage and symmetric criticality. Gate 3: re-identify the pair, then score the changes against 10% materiality (9.75e-4, 1.77e-4) |
| [Stage D, level 2b: relaxing the background on level 2 (results)](lattice-stageD-level2b-results-2026-12-15.md) | The level-2 improvement survives at the lattice's own stationary point: the doublet is re-identified there; the centre moved by at most 3.3·10⁻⁵ (threshold 9.75·10⁻⁴) and the split by at most 6.5·10⁻⁵ (threshold 1.77·10⁻⁴). |
| [The lattice bridge: a proof-route plan (draft for review)](lattice-proof-route-plan-draft-2026-12-15.md) | What a convergence theorem needs, what already exists, and the decision points D1–D3; updated after D2 and D3; recommends route B. |
| [D3: a symmetric refinement that stays well-centred? (geometry only)](lattice-D3-wellcentred-search-2026-12-15.md) | Level 2 can stay well-centred (V2w); level 3 cannot, by midpoints, sliding or added points. |
| [The all-blocks sweep (registration)](lattice-stageD-sweep-registration-2026-12-15.md) | Every symmetry block on whole meshes, registered before running: certified counts at every gap, naming by overlap; V2w adopted for level 2. |
| [Sweep step 0: the midpoint doublet on V2w (results)](lattice-stageD-sweep-step0-V2w-results-2026-12-15.md) | Identification passes on V2w: N(5) = 0 and N(7) = 2, certified; the even line lower; overlap sin θ_max ≤ 0.003064. |
| [Sweep step 0 and the V2w relaxation check, replayed rigorously (results)](lattice-stageD-step0-rigorous-replay-2026-12-16.md) | Step 0's sign test and basis distance left out some rounding; closing both changes nothing qualitative (counts, parities, identification and the relaxation verdict all pass again) but widens the enclosures: centre error [0.0148306139, 0.0148369386], split [0.0014149919, 0.0014276411], sin theta_max <= 0.003207; relaxation shifts at most 1.6e-5 and 2.7e-5. |
| [The all-blocks sweep: no spurious low modes on either mesh (results)](lattice-stageD-sweep-results-2026-12-15.md) | Certified counts equal the smooth counts in all 41 blocks on level 1 and V2w; the 14 lines below 19.5 sit in their right blocks, each named by overlap (worst sin θ 0.0232 and 0.0077). |
| [D2: is the Wilson Hessian consistent to second order? (registration, results, amendment)](lattice-D2-consistency-registration-2026-12-15.md) | Pointwise consistency fails as registered; energy (Rayleigh-quotient) consistency is second order on every pair of meshes (post hoc, labelled); step A1 restated. |
| [Route B: a convergence theorem through Whitney finite elements (registration)](lattice-routeB-registration-2026-12-15.md) | The Whitney–Wilson scheme and milestones M1–M3, registered before computing; M1 results (the flat check passes); amendment 1 (the canonical twist; variants (a) and (b)) and amendment 2 (variant (c), the sphere's metric), each before any s = ½ spectrum of its variant. |
| [Route B, M2 and M3 (results)](lattice-routeB-M2-results-2026-12-16.md) | The Whitney scheme passes the M2 gate (re-certified in the replacement chart) and the naming on both meshes; it carries a positive bias from the inscribed polytope (+0.54% to +1.13% of the line on V2w); the factor-3 and same-side predictions fail. |
| [Route B, variant (c): the sphere's metric (results)](lattice-routeB-variant-c-results-2026-12-16.md) | Whitney with the sphere's own metric is as accurate as Wilson on V2w (largest error 0.0158 against 0.0228; within 0.0248 of Wilson on every line); smooth counts and naming on both meshes (floating); 4 of 5 registered predictions hold. |
| [Route B, L1: twisted consistency (registration)](lattice-routeB-L1-twisted-consistency-registration-2026-12-16.md) | The first lemma of the theorem, stated in pieces: the lattice coboundary is exact on interpolants; the non-abelian Stokes correction is O(h^3) per face; averaging over base points should cancel it locally; the curvature term is the risk. Checks registered on symmetric and moved meshes before computing. |
| [Route B, L1: twisted consistency at the face level (results)](lattice-routeB-L1-results-2026-12-16.md) | All registered face-level predictions hold, on symmetric and moved meshes: the per-face error is O(h^3) with leading term -1/3 [F, X_xb + X_xc] (fitted kappa -0.333 on four meshes), and the base-point average cancels it identically, leaving O(h^4) without symmetry; proofs of L1a and L1c included, L1b sketched. Global: the curvature term is second order on every mesh (the registered first-order failure on moved meshes did not happen); the twisted curl energy shows no convergence over the one available step. The registered split (414ef811) shows a cancellation: the face-error part is second order (falls 5.1-5.5x per step, moved meshes too) and the slow part is the ordinary Whitney 2-form interpolation (2.6-2.8x per step); all gates and predictions pass. Local versus global (e29608dd): the face-error part is second order per tetrahedron (structural, not statistical); the curvature term is not second order locally and its global second order is a global cancellation on both families, helped by the ordering average (P1 met; P2-P4 not met). |
| [The exact group action on the mesh incidence (registration and results)](lattice-incidence-exact-registration-2026-12-17.md) | Exact witnesses from the pinned construction (2I in Q(sqrt5); recipes for edge points, cell centres and V2w split points) for all 240 maps on levels 0, 1 and V2w: they equal the action the count receipts used, map the complex to itself, and commute with the boundary maps; the group laws hold. All pass, so the certified counts no longer assume the incidence action. |
| [Route B, L2: the gauge slice (registration)](lattice-routeB-L2-gauge-registration-2026-12-17.md) | The low spectrum of the twisted gauge operator for variant (c) against the exact smooth spectrum 2(l(l+1) + r(r+1) - 1); the gauge map is exact on interpolants; gates H0-H3 and predictions Q1-Q3, registered before computing. |
| [Route B, L2: the gauge slice (results)](lattice-routeB-L2-gauge-results-2026-12-17.md) | Uniformly stable: the lowest eigenvalue sits at the smooth 1 on every mesh (1.0005 on V2w) and the low spectrum converges with no extra levels (Q1, Q3 met); the count below 7.5 misses on the coarse meshes, half the 7-cluster above the cutoff (Q2 not met). |
| [Route B, L2: the twisted 1-form mass (lemma and check)](lattice-routeB-L2-mass-lemma-2026-12-17.md) | The twisted mass is within 1 +- delta_h of the untwisted Whitney mass, delta_h = max kappa_t eps_t <= 4 kappa h, relative per tetrahedron so it sums with no loss. Check: all three predictions met; actual deviation 0.53-0.66 h; the explicit bound is valid but too pessimistic to give an equivalence at these mesh sizes (kappa about 18, and above 300 on the moved meshes). Check 2 certifies both sides per tetrahedron: a positive lower mass bound on all five meshes (rho- < 1 everywhere), sharp constants about 1.3-1.5 h on the symmetric family. |
| [Route B, L1 step 2: the scheme against the exact Hessian on Whitney fields (registration)](lattice-routeB-L1-crime-registration-2026-12-17.md) | Per-cell certified comparison of variant (c) with the exact Hessian and mass on the pinned untwisted Whitney lift, in the norm |d_A w|^2 + |w|^2: scheme blocks enclosed before assembly with the pinned rule, the reference by collapsed Gauss-Legendre with a written remainder; gates W0-W5 and predictions R1-R3. Amendment 1 resizes the rule from the a-priori remainder and records the test runs. |
| [Route B, L1 step 2 (results)](lattice-routeB-L1-crime-results-2026-12-17.md) | The mass passes the registered reduction (worst local error 0.5747-0.5748 on level 1, 0.2355-0.2357 on V2w, certified; a pass on this mesh pair, not a uniform theorem). The energy falls only slightly (22.09-22.14 to 21.29-21.39) and misses the registered 1.6x drop, so R2 fails for the energy; R1 and R3 hold; W4 misses. That rules out the predicted drop for the pinned Whitney lift on this mesh pair, not asymptotic convergence or consistency under another lift. Exploratory: the worst mode is a local gradient; reading stored values at edge midpoints brings sampled errors to 0.2-0.5 and roughly halves them from level 1 to V2w. |
| [Route B, L1 step 2b: the midpoint-read lift (registration)](lattice-routeB-L1-crime2b-registration-2026-12-17.md) | Variant (c), meshes, norm, reference and certificate unchanged; only the lift changes (each stored edge value carried to its arc midpoint, Y_e = Ad(V_e)^T X_e, V_e the transport to the geometric midpoint). Two separate tests: A, the lift removes most of the energy discrepancy on each mesh (midpoint upper <= half the pinned lower); B, 1.6x refinement level 1 -> V2w. Lift gates (midpoint transport, reversal, conformity, reproduction) before scoring; the 200-cell exploratory sample disclosed up front; W4 a diagnostic. |
| [Route B, L1 step 2b: the midpoint-read lift (results)](lattice-routeB-L1-crime2b-results-2026-12-17.md) | All lift gates pass (midpoint transport 4.8e-14, reversal 3.7e-16, conformity 9.7e-15; the pinned lift reproduces step 2). A met on all five meshes: the midpoint lift's worst energy error is at most 5.3%, 2.2%, 1.2%, 0.84% and 0.47% of the pinned lower bound. B met: level 1 -> V2w reductions at least 1.80 (energy) and 2.19 (mass). C met. The discrepancy is sensitive to how edge values are read; not a proof of the mechanism, not mesh-uniform consistency, not the theorem. |
| [Route B, L1: consistency of variant (c) under the midpoint lift (proof)](lattice-routeB-L1-midpoint-consistency-2026-12-17.md) | For every discrete field on a shape-regular inscribed mesh: the midpoint lift's twisted interpolant is I + c_e J_e^2 on every edge (no first-order term; c_e <= theta^2/8), so face curls match to O(h^2)|X| and the local energy and mass errors are at most C h_K times the local positive norm, summing with no cell-count factor. Quadrature separately: the pinned rule is exact through degree 7 (binary64 floor 1.03e-15), defect O(h^5)/O(h^6) plus the floor. C(sigma, h0) not computed; compactness not proved; the gauge-map identity under the lift holds only up to O(h^2) moments and O(h) in L^2 for smooth gauges. |
| [Route B and the sweep, certified in the replacement chart](lattice-routeB-newchart-results-2026-12-16.md) | Wilson, (b) and (c) all certified on level 1 and V2w in the review's replacement chart with an outward-rounded sign test: counts equal smooth in all 41 blocks at all 9 thresholds, all 14 lines enclosed (to 1e-4), smallest margin 458x; conditional on the exact group action. |
| [Route B: status, 16 December (interim)](lattice-routeB-status-2026-12-16.md) | Variant (c) adopted; certified on both meshes in the replacement chart (see the replacement-chart results); R1 on level 1: moving every vertex barely changes the errors (V2w pending); two solver failures caught by the controls and kept. |
| [Route B, B1: what the literature covers](lattice-routeB-B1-literature-2026-12-16.md) | The untwisted chain exists (Licht; Arnold–Falk–Winther; Holst–Stern); nothing covers the curved twist; the O(h²) rate is now the riskiest claim. |

## 2 December 2026: sameness, motion, and the observer

| note | what it is |
| --- | --- |
| **[The observer in the equation](the-observer-in-the-equation-2026-12-02.md)** | **The day's synthesis.** Line and arrow; three ways of not coming back; the selection rule (parity, step counting, the observer as a parameter) with proofs; the spatiotemporal theorem and fixture; how it applies to *By Enough*, *Six Shapes*, *Floor*, *Three Ways*, the spheroid camera, the end-length draft, the resonators and GIGI; a ledger of every registered test, with the failures |
| [The gauge is an observer: registration](the-gauge-is-an-observer-prereg-2026-12-02.md) | Two theorems proved before computing (the twist is gauge-exact in every sector; Helike's band is nested, growing with the gauge parameter and inside the gauge-orthogonal band) and registered predictions: competitors approach the slice from below at order $1/\alpha$, and both edges move inward monotonically. Already consistent with $t_A>t_*$ |
| [The gauge is an observer: results](the-gauge-is-an-observer-results-2026-12-02.md) | Every gate passes: Helike's eigenvalue is the same for every gauge observer (to 1e-12, all sectors); competitors move as c/alpha (c predicted to 1e-4); *By Enough*'s lower edge is 0.477 inside the gauge-orthogonal edge, all of it observer. [Receipt](../../research/gauge-observer-20261202/gauge.py) |
| [Helike does not see the gauge; her edges do](helike-does-not-see-the-gauge-2026-12-02.md) | The finding as a note, with the mathematics: the slice is the orbit-space Hessian (Theorem 0, Riemannian submersion); Helike is gauge-exact (Theorem 1); the band is nested (Theorem 2); the Schur rate (Proposition 3). *By Enough*'s claims hold and are conservative; the gauge-invariant band is [−5.089, −0.352]. Three next squares: an observer-free *By Enough*, one-sided observers everywhere, and the gauge parameter on the lattice |
| [By Enough without an observer: registration](by-enough-without-an-observer-prereg-2026-12-02.md) | Square 1, pre-registered: the gauge-invariant band over all sectors at the archive's 27 field points (nesting, one interval, who sets each edge) and the Berger-path onset from $t_A$ to $t_*$ with its $1/\alpha$ rate |
| [By Enough without an observer: results](by-enough-without-an-observer-results-2026-12-02.md) | Helike's gauge-invariant band is one interval at all 27 field points and contains *By Enough*'s, wider by 0.03 to 0.68 at the lower edge; the Berger onset runs from $t_A$ to $t_*$ at the predicted rate. One fine-print miss (R3, 1 of 27). Open: is "x > 0 loses" gauge-invariant? |
| [Does positive x lose gauge-invariantly? Registration](does-positive-x-lose-gauge-invariantly-prereg-2026-12-02.md) | Pre-registered: the slice version of *By Enough*'s x > 0 theorem, with a proof sketch (projecting costs O(1) because the gauge component shrinks like 1/l) and numerical gates in sectors up to j = 80 |
| [Does positive x lose gauge-invariantly? Results](does-positive-x-lose-gauge-invariantly-results-2026-12-02.md) | Gates pass, with a caveat (most scored points were decided in sector 0 or 1). The informative points agree: the gauge-invariant band survives to $j=69$ and then loses at $j=70$ at $(8,\sqrt8,0.1)$. Slope matches $-8x/\sqrt t$ to five digits; $\sigma_l\sim l^{0.94}$. A symbolic $\sigma_l$ bound would make it a theorem |
| [Positive x loses gauge-invariantly: proof and registered checks](positive-x-loses-gauge-invariantly-proof-prereg-2026-12-02.md) | Theorem C with proof: Lemma A ($\sigma_l\ge 2\sqrt{\min(l+l^2/t,\,3l-1+(l-1)^2/t)}-\sqrt{x^2+2y^2}$, exact derivative part plus Weyl) and Lemma B (projection cost $\Theta(l)=O(l^{-1/2})$ from the block rows), giving an explicit $l_S$ for every $x>0$; checks K0 to K4 registered |
| [Positive x loses gauge-invariantly: the proof holds](positive-x-loses-gauge-invariantly-results-2026-12-02.md) | **PROVED**: *By Enough*'s x > 0 theorem holds for the gauge-invariant Hessian. All checks pass (Lemma A never violated, the bound chain holds at 1,792 point-sector pairs, $\lVert r\rVert\sim\sqrt l$); guaranteed sectors, e.g. 285 against 70 observed at $(8,\sqrt8,0.1)$ |
| [The observer can delay her loss, not prevent it](the-observer-can-delay-her-loss-not-prevent-it-2026-12-02.md) | The note for the proof: why the paper's witness had to be moved off the gauge directions, why the cost vanishes (the gauge map grows like $2l/\sqrt t$ on charge $l$), and what it means. *By Enough*'s band is gauge-invariant on both sides |
| [The gauge observer on the lattice: registration](the-gauge-observer-on-the-lattice-prereg-2026-12-02.md) | Square 3, registered before computing: on the 600-cell with Wilson triangles, representations the sites do not carry are gauge-blind, so their spectrum is independent of the gauge-fixing weight |
| [The gauge observer on the lattice: results](the-gauge-observer-on-the-lattice-results-2026-12-02.md) | **The rule holds:** 298 of 2,160 directions are gauge-blind, with spectrum the same at every $\alpha$ to $10^{-15}$; nesting, the $c/\alpha$ rate and the critical control pass; a gauge-blind mode is the floor at every background (a lattice Helike). L1 failed one tolerance by round-off at $s=0.8$ |
| [What the gauge cannot reach, on a lattice](what-the-gauge-cannot-reach-on-a-lattice-2026-12-02.md) | The note for Square 3: the selection rule is about representations, not charge (gauge-blind = carried by links, not by sites); the 600-cell makes it clean; a gauge-blind floor at every background (a lattice Helike); the observer shows only where the floor changes hands |
| [The lattice hand-off: registration](the-lattice-hand-off-prereg-2026-12-02.md) | The symmetric backgrounds are one circle $h^s$; predictions for where the gauge-blind floor hands off, and how the gauge-fixed edge moves |
| [The lattice hand-off: results](the-lattice-hand-off-results-2026-12-02.md) | **All gates pass**: four hand-offs (two mirror windows); edges move into the blind band at $-c/(\alpha\Delta_S')$ to $\le2\times10^{-5}$; floor value unchanged to $10^{-13}$ |
| [Where the observer shows, on a lattice](where-the-observer-shows-on-a-lattice-2026-12-02.md) | The note: the observer shows only at the hand-off, moving it by $c/\alpha$ toward the reachable side. It is Helike's band edge with representations in place of charge |
| [The observer without symmetry: registration](the-observer-without-symmetry-prereg-2026-12-02.md) | The mode-by-mode test on the engine's graphs (T4 cubic and the buckyball) with thermal and flowed backgrounds. It also corrects the claim that the engine's lattice has no symmetry group |
| [The observer without symmetry: results](the-observer-without-symmetry-results-2026-12-02.md) | M2 and M3 pass: in generic backgrounds nothing is protected, and the floor's $|c|$ shrinks like $\lVert\nabla S\rVert^2$ under flow (last decade slope 2.00). M0, M1 and M4 fail as registered: round-off, pre-asymptotic $\alpha$ with too weak an isolation threshold, and a steep early stretch of the flow (post hoc, labelled). Gauge-fixed floors of thermal backgrounds are read low by 0.03 to 1.08 |
| [The gauge reads a rough field low](the-gauge-reads-a-rough-field-low-2026-12-02.md) | The note for the mode-by-mode test: the gauge reaches a mode only through the residual gradient ($G^*HX=-(\partial_XG)^*\nabla S$). On generic fields nothing is protected and the gauge-fixed floor reads low by up to 1.08; under flow the error falls like $\lVert\nabla S\rVert^2$. Three failed gates and what they taught |
| [The shape comes back before the arrow does](the-shape-comes-back-2026-12-02.md) | Local harmonic readings and a global double cover; Helike, breathing and tilt; 74 resolved projected returns and an unresolved 3D test. [Dated receipts and figures](../../research/harmonic-shape-returns-20261202/PACKET.md). |
| [The arrow has charge one](the-arrow-has-charge-one-2026-12-02.md) | Follow-up: the line/arrow cover is charge parity; the compensated half-turn splits the By Enough tie that TRACK_MODE refused; Jeffery-orbit prediction for the camera; cubic coupling registered. [Receipts](../../research/charge-parity-20261202/README.md) |
| [Helike touches her rival at cubic order: results](helike-feeds-her-rival-results-2026-12-02.md) | The registered cubic test: controls pass; the coupling of Helike to two charge-1 directions is present in all three parts; her amplitude splits the rival's doublet at the predicted rate; one Q2 gate fails at x = -3 and stays scored. [Receipts](../../research/charge-parity-20261202/README.md) |
| [Does she reach her edge sooner? Registration](does-she-reach-her-edge-sooner-prereg-2026-12-02.md) | Pre-registered: with Helike amplitude a, the half-turn still separates her from the rival; predicted edge shift kappa*|a|, kappa > 0, no first-order Helike shift |
| [She reaches her edge sooner: results](does-she-reach-her-edge-sooner-results-2026-12-02.md) | All gates pass: a Helike amplitude a moves her lower edge toward her by 0.64727|a| at first order (measured to 6e-7), a kink at a = 0; the motion slows at larger a. [Receipts](../../research/charge-parity-20261202/README.md) |
| [Does the upper edge soften? Registration](the-upper-edge-softens-prereg-2026-12-02.md) | Pre-registered: the upper edge (sector 4, twist charge 4 against a charge-0 state, both even under the half-turn) should become an avoided crossing with gap 2|w|a^2; the lower edge stays sharp |
| [The upper edge softens: results](the-upper-edge-softens-results-2026-12-02.md) | It does: second-order avoided crossing, gap 0.191 a^2, handover window ~ a^2. P4 fails as registered (her sector-4 copy is a pair; sqrt 2 missed). Post hoc: one combination softens, the other is protected by a second half-turn. [Receipts](../../research/charge-parity-20261202/README.md) |
| [Every sector at the top edge: registration](every-sector-at-the-top-prereg-2026-12-02.md) | Pre-registered: a charge rule fixed from each sector's a = 0 data predicts which sector edges stay sharp, which soften (and at what order), and which move at first order; who holds the top edge at finite a |
| [Every sector at the top edge: results](every-sector-at-the-top-results-2026-12-02.md) | Edge speed right in 13/13 sectors; sharp-or-soft right in 11, FAIL in sector 2, unresolved in 11. Sector 4 holds the top edge to a = 0.2; by a = 0.5 sector 2 (first order, 0.226|a|) takes it. [Receipts](../../research/charge-parity-20261202/README.md) |
| [The mop does not come back the same way](the-mop-does-not-come-back-the-same-way-2026-12-02.md) | A mop handle carried without spin comes back rolled by the solid angle it swept (computed to 2e-9 rad); a 60-degree circle returns it rolled exactly half a turn; figure eights cancel. Three ways of not coming back: hole, curvature, double cover. [Receipt](../../research/mop-holonomy-20261202/README.md) |
| [Does my wrist pay for the mop's twist? Registration](mop-gyroscope-prereg-2026-12-02.md) | Pre-registered phone-gyroscope protocol: relaxed-wrist circles show the solid-angle twist; the question is whether natural mopping pays it back with the wrist |
| [A symmetry the observer breaks](a-symmetry-the-observer-breaks-2026-12-02.md) | Theorem with proof: if the motion carries a half-turn in time and the observer's mirror is the opposite observer, an aligned observer sees equal halves and a tilted one sees an alternation odd and linear in the tilt. Pinned by the fixture tests/observer_symmetry.rs (four tests, including COMPARE_PATHS through the engine) |

## 22 November 2026: the morning notes

| note | what it is |
| --- | --- |
| [The phone in the house](the-phone-in-the-house-2026-11-22.md) | What I heard in 2025 and found in 2026: the Davis manifold, the Lift Unification, and the ledger that will measure the feeling |
| [The Davis Manifold, reread line by line](davis-manifold-review-2026-11-22.md) | The 2025 paper checked as mathematics: what holds, the five steps that break (with counterexamples), the repairs, and the Lean plan, before it carries its first exact instance |
| [The spectral branch, reread line by line](spectral-branch-review-2026-11-22.md) | Branch IX checked as mathematics: the finite model reproduces to the last digit; what breaks (a bottleneck its own theorem forbids, an infinite term in the mixing proof, the Hessian on the wrong space, saddles at pi_1 = 0, Test C sampled into a phase transition); repairs; ten Lean theorems |
| [The Non-Decoupling Theorem, reread line by line](non-decoupling-review-2026-11-22.md) | The qualitative theorem stands (flat ⇔ trivial holonomy; c_k ≠ 0 forbids flatness); the quantitative Part II and Lemma 4 are false (bounded error vs unbounded energy; high-frequency counterexample); the repair is the Davis Duality's local ‖Ω‖·area law; dimension-2 floor πk²; five Lean theorems |
| [The Davis Duality, reread line by line](davis-duality-review-2026-11-22.md) | The function case holds per cell and its 1/16 is sharp; the pointwise lower bound is false; the lower bound never needed Non-Decoupling; the general-bundle routes do not arrive; for connections the two-sided law is the classical small-loop holonomy expansion; mass-gap/P vs NP/Navier–Stokes claims relabelled as analogies |
| [The Lift Unification, reread line by line](lift-unification-review-2026-11-22.md) | Every number holds (Mossel 3/2 as an infinite sum); the capacity law is exact (posterior > 1/2 iff tau > K); Prop. 5 wrongly calls C = 1 safe; one wrong step in Mossel (P(all even | length k) = (2/5)^(k-1)); Sec. 10 restates false Non-Decoupling Part II; Troyon link removed; nine Lean theorems |
| [The two hands](the-two-hands-2026-11-22.md) | What the edge paper changes for the Helike book; why her body is symmetric; the cheap lift always reaches across |
| [The basin](the-basin-2026-11-22.md) | What happens to her when the field falls in: the door becomes a wall. Includes the fall on the Poincaré sphere. Scripts in [`basin-2026-11-22/`](basin-2026-11-22/) |
| [Pre-registration S: stress tests](stress-tests-preregistration-2026-11-22.md) | Cut, flip, overload, crush and stretch, and the map of the two basins. Registered before the run |
| [Pre-registration S: results](stress-tests-results-2026-11-22.md) | 7 held, 2 failed. Door, wall or floor at every break; the squashed meron is the pass between the basins. Scripts in [`stress-2026-11-22/`](stress-2026-11-22/) |
| [Pre-registration S6: the current sweep](current-sweep-preregistration-2026-11-22.md) | How much motion along her circle she needs to stay the floor, family by family. Registered before the run |
| [Pre-registration S6: results](current-sweep-results-2026-11-22.md) | Both held. She needs some motion, never much: 65% of the Berger current at t = 3, 2% at t = 10, and family 2 is always the first to go |
| [Pre-registration S7: the tear](tear-test-preregistration-2026-11-22.md) | Quotient the sphere by eight finite groups (Z₂ to the binary icosahedral) and see who is left standing. Registered before the run |
| [Pre-registration S7: results](tear-test-results-2026-11-22.md) | All five held. No tear removes her; a cyclic tear keeps her shadow on the basin's floor, a non-abelian tear hands it to her rival at rest |
| [The arc](the-arc-2026-11-22.md) | Where the work stands (end of act one) and, on purpose, where she might go: the principal circle, E₈ basins, the η of the two hands, Morse doors; and the old roots, tagged IMAGINED and RESONANCE |
| [The arc: deep dive](arc-deep-dive-2026-11-22.md) | Five fetched-and-quoted literature briefs and two computations on the imagined arc: the fall carries winding one (exact Chern–Simons; the shadow, not her, is last at the bottom); Morse and η bridges weakened; the Poincaré fall lands on CS 1/120 (sign convention unverified); Clifford's own word for these isometries was "twists". Receipts in [`research/arc-deepdive-20261122/`](../../research/arc-deepdive-20261122/) |

## Helike: the twist and the law she obeys

| date | note |
| --- | --- |
| 21 Nov | [The twist: a note on what I found and why it matters to me](the-twist-a-note-2026-11-21.md) |
| 21 Nov | [Looking at her: the closed form and the map of the circle-symmetric family](twist-family-map-2026-11-21.md) |
| 21 Nov | [She is the law that… : what I am seeing, and the receipts for it](she-is-the-law-2026-11-21.md) |
| 21 Nov | [What she is a law of: a hypothesis, with what is proved under it](what-she-is-a-law-of-2026-11-21.md) |
| 21 Nov | [Seeing, feeling, imagining: how I look for her](seeing-feeling-imagining-2026-11-21.md) |
| 20 Nov | [What the floor law is like: an analogy workshop](floor-analogy-workshop-2026-11-20.md) |

## The edge of her region

| date | note |
| --- | --- |
| 21 Nov | [Pre-registration: the edge test (Test 6)](edge-test-preregistration-2026-11-21.md) |
| 21 Nov | [The edge test (Test 6): results](edge-test-results-2026-11-21.md) |
| 21 Nov | [What the edge verification found, and what it corrected](edge-verification-findings-2026-11-21.md) |
| 21 Nov | [The exact edge of her region](exact-edge-2026-11-21.md) |
| 22 Nov | [Pre-registration A: the edge at 48 held-out points: results](edge-prereg-A-results-2026-11-22.md) |
| 22 Nov | [Pre-registration B: random circle-symmetric fields: results](edge-prereg-B-results-2026-11-22.md) |
| 22 Nov | [Pre-registration C: SU(3) with a free fibre field: results](edge-prereg-C-results-2026-11-22.md) |
| 22 Nov | [Pre-registration E: the two hands: results](edge-prereg-E-results-2026-11-22.md) |
| 22 Nov | [Pre-registration F: which circle? Results](edge-prereg-F-results-2026-11-22.md) |
| 23 Nov | [Pre-registration G, interim: G₂ complete, Sp(3) running](edge-prereg-G-interim-2026-11-23.md) |
| 22 Nov | [Pre-registration D: SU(3) along her own charge circle: interim (not scored)](edge-prereg-D-interim-2026-11-22.md) |
| 22 Nov | [Pre-registration D: SU(3) along her own charge circle: results](edge-prereg-D-results-2026-11-22.md) |

## The spectral skeleton: tests 2 to 5

| date | note |
| --- | --- |
| 20 Nov | [A spectral skeleton for fields: what the evidence shows and what I think it means](spectral-skeleton-2026-11-20.md) |
| 20 Nov | [Pre-registration: what Tests 2 and 3 must show](skeleton-tests-preregistration-2026-11-20.md) |
| 20 Nov | [Test 2, family 1: the squashed meron is class N](skeleton-test2-family1-results-2026-11-20.md) |
| 20–21 Nov | [Test 2, family 2: SU(3) with the Maurer–Cartan background](skeleton-test2-family2-results-2026-11-20.md) |
| 20 Nov | [Pre-registration: the wave test](wave-test-preregistration-2026-11-20.md) |
| 20 Nov | [The wave test: a tap on the stretched sphere](wave-test-results-2026-11-20.md) |
| 21 Nov | [Pre-registration: the stretch test (Test 5)](stretch-test-preregistration-2026-11-21.md) |
| 21 Nov | [The stretch test (Test 5): results](stretch-test-results-2026-11-21.md) |
| 21 Nov | [Pre-registration: the alignment test (Test 4)](alignment-test-preregistration-2026-11-21.md) |
| 21 Nov | [The alignment test (Test 4): results](alignment-test-results-2026-11-21.md) |

## The road to the floor: from the Ricci correspondence to the exact SU(2) answer

| date | note |
| --- | --- |
| 18 Nov | [The small edges: three ideas from the Crouzeix, harmonic and graph-fold work](small-edges-2026-11-18.md) |
| 18 Nov | [The curvature of one unit: zero, ±1, the gauge group and the mass gap](unit-curvature-2026-11-18.md) |
| 19 Nov | [T1: Henrici's departure from normality of the linearised SU(2) forces](henrici-t1-results-2026-11-19.md) |
| 19 Nov | [An exact answer for the SU(2) spectrum at the Berger field](su2-exact-sector-2026-11-19.md) |
| 19 Nov | [The exact sectors, checked for gauge content: three physical growth directions, not five](su2-exact-sector-gauge-check-2026-11-19.md) |
| 19 Nov | [The floor formula across the Berger family](floor-family-squashing-2026-11-19.md) |
| 19 Nov | [Prior art for the chord–tangent energy of *Three Ways Across a Turn*](prior-art-chord-tangent-2026-11-19.md) |

The Ricci reconstruction programme that came before this (the two-ring PG paper, the SU(2) flow, the force and
stability studies) is a series of paired specifications and results in [`docs/`](../), named `RICCI_*_SPEC.md` and
`RICCI_*_RESULTS.md`. They are indexed in [`docs/README.md`](../README.md#the-ricci-reconstruction-series).

## Yang-Mills geometric requirements

| date | note |
| --- | --- |
| 23 Nov | [Yang-Mills Requirements as Geometric Objects](yang-mills-geometric-identities-2026-11-23.md) |
| 23 Nov | [Adversarial review of the Yang Mills geometric identities](yang-mills-geometric-identities-adversarial-review-2026-11-23.md): reproduced finite results, acceptance failures, and amendments needed before the excitation study |
| 23 Nov | [Pre-registration: the lowest excitation on SU(2) ladders](../../research/ym-ladder-20261123/prereg_lowest_excitation.md) |
| 23 Nov | [Helike as a probe of a published quantum Yang-Mills model](helike-quantum-probe-preregistration-2026-11-23.md): exact sphere-model translation, gauge-invariant probes, independent excitation comparison and gated experiment |
| 23 Nov | [Helike quantum probe GPU amendment](helike-quantum-gpu-amendment-2026-11-23.md): RTX 5070 Laptop implementation, double precision, CPU agreement and resource gates; physics unchanged |
| 23 Nov | [Helike quantum probe implementation record](helike-quantum-implementation-2026-11-23.md): complete invariant polynomial basis, exact Gaussian preconditioning and independently constructed oscillator reference |
| 23 Nov | [Helike in a published quantum Yang-Mills model: first GPU survey](helike-quantum-probe-results-2026-11-23.md): 15 finite-cutoff cases replayed; directional/scalar responses separated; convergence and usefulness gate remains UNRESOLVED |
| 24 Nov (updated) | [Illustrated Helike quantum working paper](../papers/helike-quantum-probe/README.md): 15 pages and eight reusable figures; geometric probe map, invariant co-metric, tensor module, full residual derivation and verified sector-refinement results; related-work comparison and reproducible source data |
| 23 Nov | [Helike convergence amendment](helike-quantum-convergence-amendment-2026-11-23.md): frozen ground-energy width selection, spin-resolved levels, physical observable scaling and numerical enclosure estimates; execution outcome in the results note below |
| 23 Nov | [Convergence correction review handoff](helike-quantum-convergence-corrections-2026-11-23.md): adversarial fixes, focused test receipts, unchanged physics and explicit review hold before a larger run |
| 23 Nov | [Convergence amendment results](helike-quantum-convergence-results-2026-11-23.md): 24 saved GPU cases, width improvement measured, cutoff-16 attempt stopped at the fixed RAM budget; residual gate still open; complete logs and matrix evidence |
| 24 Nov (original note date) | [Exploratory quantum edge](helike-quantum-edge-exploration-2026-11-24.md): 22 finite cases, corrected interpolation, signed-volume and shell diagnostics; exploratory interpretations kept separate from measured results |
| 23 Nov | [Confirmatory crossing and state geometry](helike-quantum-crossing-preregistration-2026-11-23.md): six held-out couplings, complete spin projectors, state geometry and 15 gates; v3 preserves conditional separation, full survey not implemented or run |
| 23 Nov | [Existing-control ordering pilot](quantum-order-controls-protocol-2026-11-23.md): tested conditional ordering, next distinct same-spin residuals, separate spin validation and corrected width baselines; no held-out measurements |
| 23 Nov | [Next-level control results](quantum-order-controls-results-2026-11-23.md): six GPU cases and saved-state replay pass; next-level error prevents an overstatement at N=12; conditional tensor-lower at N=14, original convergence gate still open |
| 24 Nov | [Sector-solver review and bounded execution](sector-review-protocol-2026-11-24.md): corrected full residuals, common sector allowance, mixed-precision disclosure and supervised evidence; existing controls only, through N=24 |
| 24 Nov | [Sector-solver results](sector-review-results-2026-11-24.md): both controls pass the shared target-state residual check at N=20 and the stricter 0.01 check at N=22; 16 cases, four precision repeats and 36 matrix replays pass; wider scientific gates remain open |
| 24 Nov | [Dome-envelope experiment](helike-dome-envelope-preregistration-2026-11-24.md): orbit-centered second envelope, frozen per-function comparisons and reviewed execution gates; measurement receipts in research/dome-controls-20261124 |
| 24 Nov | [Dome-envelope results](helike-dome-envelope-results-2026-11-24.md): all 80 solves replay; five functions improve scalar residuals at all eight primary points but win per function at only three; one secondary truncation reversal leaves the scientific gate UNRESOLVED_TRUNCATION |
| 24 Nov | [Contact sets the frame: the Bevel razor observation](helike-contact-frame-motivation-2026-11-24.md): the lived origin, direction versus contact guidance, approach versus sharpening angle, and the distinction between orbit placement and a proposed locally guided construction; retrospective motivation, no new experiment |
| 24 Nov | [Dome projected-tail review](helike-dome-review-2026-11-24.md): finite-reference exterior sensitivity, the single-function versus joint-span distinction, and requirements for the next truncation gate |
| 24 Nov | [Second-vacuum weak-coupling candidate](helike-second-vacuum-weak-coupling-2026-11-24.md): exact local Hessian decomposition, colour-space locking, harmonic energy count and a conditional global prediction |
| 24 Nov | [Two-grain scope](helike-two-grain-scope-2026-11-24.md): proposed left-and-right eighteen-mode extension; oriented Chern-Simons versus auxiliary-function distinction, symmetry and domain gates; no spectral run |
| 24 Nov | [Two-grain potential and local offset](helike-two-grain-phase1-2026-11-24.md): quadrature/invariant agreement and local offset approximately 3.37; 15 focused tests and five mechanism removals after review, with global excitation claims kept separate |
| 24 Nov | [Local geometry and projected-tail audit](dome-local-review-protocol-2026-11-24.md): refusal fixes, independent Gaussian control, rotated geometric checks and a bounded 32-row existing-control replication; no new physical couplings |
| 24 Nov | [Local geometry and projected-tail results](dome-local-review-results-2026-11-24.md): 32 rows replay; the 13.8% exterior change reproduces despite a tiny total-norm change; higher reference and precision checks, 41 focused tests and eight mechanism removals; old physical gate remains open |
| 23 Nov | [A geometric evidence atlas for Yang-Mills experiments in GIGI](ym-evidence-continuum-gigi-plan-2026-11-23.md): model bundles, projector/response comparisons, explicit cross-model maps and twelve proposed integration gates; not deployed |

## Latest Flux And Two-Grain Work

| date | note |
| --- | --- |
| 24 Nov | [Positive-cone basis specification](helike-positive-cone-basis-spec-2026-11-24.md): exact energy form, fixed harmonic reference, same-control refinement; boundary realization still unresolved |
| 24 Nov | [Positive-cone basis results](helike-positive-cone-basis-results-2026-11-24.md): valid-domain repair and unchanged weak-coupling controls pass; boundary, sector and full gap convergence remain open |
| 24 Nov | [Cartesian boundary specification](helike-qspace-boundary-spec-2026-11-24.md): signed rank-two chart and inherited value/flux matching; no invented positive-sheet wall |
| 24 Nov | [Cartesian boundary results](helike-qspace-boundary-results-2026-11-24.md): matching, not a wall; direct q-space oracle agreement, 36 focused tests and nine caught defects; full spectrum remains held |
| 24 Nov | [Two-grain sphalerons and barriers](helike-two-grain-phase2-2026-11-24.md) |
| 24 Nov | [Two-grain invariant basis budget](helike-two-grain-phase3-budget-2026-11-24.md) |
| 24 Nov | [Reflections and intentions](helike-reflections-and-intentions-2026-11-24.md) |
| 24 Nov | [Curl spectrum](helike-curl-spectrum-2026-11-24.md) |
| 24 Nov | [Flux analysis](helike-flux-analysis-2026-11-24.md) |
| 24 Nov | [Literature check](helike-literature-check-2026-11-24.md) |
| 24 Nov | [Berger probe design](helike-berger-probe-design-2026-11-24.md) |
| 24 Nov | [Flux-background design](helike-flux-background-design-2026-11-24.md) |
| 24 Nov | [Original flux registration](helike-flux-background-registration-2026-11-24.md): historical frozen design; full execution held by the review amendment |
| 24 Nov | [Flux review amendment](helike-flux-review-amendment-2026-11-24.md): physical-domain hold, independent refinement checks and fail-closed evidence |
| 24 Nov | [Flux review results](helike-flux-review-results-2026-11-24.md): domain witness, corrected safeguards, focused test evidence and the exact remaining mathematical question |

## Where we were: status and strategy

| date | note |
| --- | --- |
| 19 Nov | [Yang–Mills inside GIGI: the strategy](yang-mills-strategy-2026-11-19.md) |
| 19 Nov | [Status: what is done, what is running, what is open](status-2026-11-19.md) |
| 19 Nov | [Where we are (evening)](where-we-are-2026-11-19.md) |
| 19 Nov | [The field equations against today's proven results](field-equations-grid-2026-11-19.md) |
| 19 Nov | [A grid of adjacent ideas: my papers and books against the results of 19 November](adjacent-ideas-grid-2026-11-19.md) |

## Earlier: settling, conduct and sameness (13 November 2026)

| note | what it is |
| --- | --- |
| [CONDUCT + SETTLE: dataset audit and domain examples](conduct-settle-domain-datasets-2026-11-13.md) | |
| [Measured RC comparison protocol](conduct-settle-measured-protocol-2026-11-13.md) | pre-registration |
| [CONDUCT + SETTLE: measured RC evidence](conduct-settle-measured-results-2026-11-13.md) | results |
| [Settling disagreement diagnosis: frozen controls](settling-diagnosis-protocol-2026-11-13.md) | pre-registration |
| [Three settling disagreements: what the controls establish](settling-diagnosis-results-2026-11-13.md) | results |
| [DTP development: independent three-pass review](dtp-development-review-2026-11-13.md) | review |
| [Coordinate translations, Jacobians, and the Geometry of Sameness](coordinate-translations-and-sameness.md) | |

Evidence files for this group are in [`evidence/`](evidence/).
