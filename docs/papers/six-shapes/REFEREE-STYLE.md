# Style referee report: The Six Shapes of the Small Room

Scope: wording, notation, cross-references and flow only. No statement, proof step, number or standing was changed
(one exception, flagged under "For Bee to confirm"). The paper compiles cleanly; the only undefined references are the
pre-existing `NEEDED:` citations. The original files are backed up at `/tmp/sixshapes-orig/`.

## What already worked
- Every section opens with its result in one sentence and then an "In plain words" aside. All analogies (valley,
  landscape, pitch) sit inside those asides. None appear in a proof.
- First person singular throughout. No "we" or "our" anywhere.
- Standings are stated on every result and match the intro's list.

## What I changed

**1. Notation collisions (the main problem: sections were written separately).**
- `m` was both the charge and the name for `\qmc` (Prop. 2.x, proof of Prop. 3.x). Renamed the latter `\bar q`.
- §6 used `B` for the inner product, but §4 uses `B` for the Killing form. §6 now uses `<.,.>`.
- §6 used `T_a = iota(e_a)`, but `T_a` is the su(2) basis of §2. Renamed to `Z_a`, matching §4's `Z_k = phi(e_k)`.
- §6 used `J` for the embedding map, for a Jacobian and (elsewhere) for `Hess W`. The map is now `\iota_*`, and the
  Jacobian is no longer given a letter.
- §6 used `P` for the scaled vacuum (and `P` is also a projection, the half-turn and a potential-energy integral). Added
  the macro `\pmc` (= g qmc) to paper.tex and used it throughout §6.
- §6 used `X = gq` (clashing with the rows X_k) and `W_g` (one letter from `W_\g`). The scaled field is now `p`,
  and `W_g`, `V_g` are just the paper's `W`, `V`.
- §4 wrote the circle angle as `theta` (also the long root and the coframe) while phi is a homomorphism there. It is now
  `\vartheta`, with a one-line note.
- `\epsilon_{klm}` changed to `\varepsilon_{klm}` in §4, to match §2 and §3.
- `u = t^{-1/2}` is now defined once in §2 and in the intro, not redefined in four sections.
- su(2) basis: §4 and §5 now say `e_k = T_k` (the basis from §2), so there is one basis, not three.

**2. Repetition removed.**
- §4 restated the whole setting of §§2 and 3 and repeated Lemma 3.2 (gradient/Hessian) as its own lemma `lem:hessW`. I
  deleted the duplicate lemma, cut the setting down to a short recall, and pointed all 13 references at Lemma
  `lem:gradW` or Proposition `prop:Videntity`, whichever holds the fact being used.
- §§6, 7, 8, 9 and 10 each re-derived the setting and redefined `E_{k,m}`. Each now gives a short recall with
  references.
- The "reduced model only, H2b needed" scope paragraph appeared in nearly every section. Remark `rem:scope` now says
  once that it applies everywhere, and the later sections point to it in one line.

**3. Cross-references fixed.**
- H2b was sent to §9 (fences) in §§4 and 5. It now goes to §10, where it is stated.
- "Compact resolvent (Section 3)" now points to Theorem A (§2). The same fix in §4 Step 8.
- "The superpotential section" and "the six-shapes section" in §7 are now real `\ref`s.
- §10 "Section 8" for the general-g ordering now points to §4 (Corollary `cor:vacuaB`).
- "Step 4" in the intro and §10 means Step 4 of my register, not Step 4 of §4's proof. It is now labelled that way.

**4. Definitions at first use.**
- H8 was used in the intro, (T6), before it was defined (the definition was in §10). The intro now defines its core
  and points to §10 for the full statement.
- Intro (T4) called the straight-segment quantity a "length L". §6 computes an action `A_straight`. The intro now
  matches §6, and so does the notation table.

**5. Transitions.** Added a closing sentence to §§2, 4, 5, 6, 7, 8 and 9 that says what the next section does and why.

**6. Notation table (App. B).** Fixed the wrong "defined in" entries (C, E_0, E_{k,m}, phi_0, M, K, mu_2). Fixed
`X` to `\mathbf X`, and removed the nonexistent `H(s)`, `V_s` and "unit Berger sphere" (the normalization has radius 2,
Remark `rem:radius`). Added rows for the symbols that were missing: Y_k, Q, kappa, c_g, src, pmc, W_1, V_1, A,
iota_*, kappa_ad, e_2, and the s-dependent frequencies.

**7. Small things.** Theorem-name capitals in §§6 and 7. One "Standing:" format throughout. "Physical room" changed
to "physical theory" in §7. §5's plain aside now names the well it talks about.

## For Bee to confirm
- **(T5) standing in the intro.** It said that counting eigenvalues near the quasimodes "uses cited localization
  [Simon]". §7's own Remark `rem:origin-counting` says that step needs Hypothesis (S) and is not proved. I reworded the
  intro to match §7. Please check that the section is the version you intend.

## Left as is (flag only)
- `sigma` means four things: the coframe sigma^k, the singular values in Lemma `lem:cq`, the Gaussian variances in §7
  and the floor nS/2. Each use is local and defined, but a future pass could rename the variances (e.g. `v_k`, as
  App. A already does).
- `a` means the sources (a,b,b), the vacuum scalings a_k (§4), the operators a_j (§3) and the Gaussian centre a = qmc
  (§9, App. A). App. A mirrors the certification code, so I did not rename it there.
- §5 keeps `\hat m` for g qmc (as the vector of diagonal entries). §6 now notes that it is `\pmc`.

## On density
The paper is dense, and it should be: every claim can be checked. What keeps it readable is the layering, which is
already there. Each section opens with one plain sentence, then an aside, then the exact statement. A reader who stops
after the aside still knows what was proved and how firmly. Most of the "explosion in length" risk came from each
section re-explaining the setup. Cutting that repetition made the paper shorter and easier at the same time, with no
detail lost.
