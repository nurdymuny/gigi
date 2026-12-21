# The Right Energy, the Wrong Response

Version 1 and independent mathematical audit, shared on the research branch.
No live engine claim. Earlier registered artifacts
are preserved.

## Novelty and source ledger

| Item | Primary source / exact comparison | Disposition |
|---|---|---|
| Constrained quadratic and penalty | [Benzi, Golub, Liesen (2005), §8.2, printed pp.47–48, (8.8)–(8.11)](https://page.math.tu-berlin.de/~liesen/Publicat/BenGolLie05.pdf). Set constraint B=G*, g=0, A=H-mu I. They assume the unmodified A is PSD, B has full row rank, and ker A intersects ker B trivially. Their penalty converges at O(1/gamma) and can be ill-conditioned. Here only the restriction and penalized shifted form must be positive. | Classical; no new penalty method. |
| Sharp work factor | [Brannick, Frommer, Kahl, MacLachlan, Zikatanov, ETNA 37 (2010), printed p.284, (3.10)](https://etna.ricam.oeaw.ac.at/vol.37.2010/pp276-295.dir/pp276-295.pdf). A_c=T, S_A=T-C D^-1 C*, gamma=sup normalized cross pairing=||T^-1/2 C D^-1/2||, gamma²=rho. Their inequalities invert to the exact factor 1/(1-rho). | Directly subsumed under matching SPD hypotheses. Rearrangement into a tolerance-specific generalized eigenvalue is useful, not a priority claim. |
| Constrained PDE augmentation | [Greif, Schötzau, TR-2006-01, p.2, §3 Thm.3.3, §4 (4.1)–(4.2)](https://www.cs.ubc.ca/sites/default/files/tr/2006/TR-2006-01_0.pdf). Maxwell mixed problem retains divergence constraint; augmentation of leading block leaves solution unchanged, and their preconditioner has spectral equivalence to A+M. | Different objective. Our error arises when the constraint is removed and replaced by a finite penalty; a saddle system with G*u=0 still has exact horizontal solution. |
| Gauge equivariance and protected modes | [What the Gauge Cannot Reach, pinned source](https://github.com/nurdymuny/gigi/blob/44e7e15a7ff9d610e37136772cf4baf02ea99690/docs/papers/what-the-gauge-cannot-reach/paper.tex), §1 (selection, nesting, rate) and coupling identity; [By Enough v2 research record](https://www.davisgeometric.com/research/papers/by-enough), [v2 DOI](https://doi.org/10.5281/zenodo.25068826), source 991d3775bc90aaf50a21943ef7bea3c323612454, theorem "The floor on a domain". The site confirms exact multiplicity two on D, j=0..79 interval boxes plus tail j>=80. The independent reviewer resolved the DOI to the December 10 version 2 record. | Imported theorem; no duplicate floor or Ward-identity novelty. |
| Strengthened CBS provenance | [Eijkhout and Vassilevski, SIAM Review 33 (1991), 405–419](https://doi.org/10.1137/1033098). Publisher abstract confirms the survey of the strengthened CBS inequality, including algebraic proofs and multilevel applications. Full text was not accessible; the exact comparison remains the verified Brannick et al. Eq. (3.10). | Cite as a classical survey, not an established first-priority claim or unverified equation citation. |
| Background gauge and Nielsen analogy | [Suzuki, PTEP 2015 103B03, Eqs. (2.35)–(2.37)](https://arxiv.org/pdf/1507.02360) gives the quadratic background-gauge term and labels unit coefficient Feynman gauge. [Nielsen, NPB 101 (1975) 173–188](https://doi.org/10.1016/0550-3213(75)90301-6), publisher abstract: gauge-parameter variation of the effective potential and accompanying change of field. | Identify classical normalization; qualitative analogy only, not quantum correspondence or a claim that b alone determines the response at noncritical fields. |
| Methodological connection | [Bélusca-Maïto, Ilakovac, Mađor-Božinović, Stöckinger, 2004.14398v2 §6, (6.1),(6.5),(6.6)](https://arxiv.org/abs/2004.14398v2); [same authors plus Kühler, 2109.11042v2 §§8.1–8.3, (8.11)–(8.14)](https://arxiv.org/abs/2109.11042v2). They calculate BMHV counterterms via ST-breaking diagrams and verify the Ward identities by ordinary diagram computations, including two- and four-photon transversality and the zero-photon-momentum fermion vertex relation. The checks follow from restored ST but are an independent calculation. | Methodological inspiration, not the same operation, no quantum counterpart asserted. |
| Geometry-specific result | Current registration, exact j0 and post-hoc j2 certificates; Theorem 3.2 tail in draft. | New to this research record: distinct response observable in this family; registered contrast, exact load witnesses, sharp individual thresholds, and uniform tail using known coupling identity/floor/Casimir. No exhaustive priority claim. |

## Independent checks

- Frozen panel: 18 backgrounds, five reduced sectors each, 90 problems.
  Six alpha levels and two tolerances. At alpha=1 all 90 lie in the previously proved floor box. At alpha=1/4 eight shifts were inadmissible (not work failures of an SPD resolve); no exclusions from case denominator.
- Exact receipt verifier: 288 matrix tests, independently implemented Fraction determinant/solve. All passed. At t=4,x=-2,y=3,j=0, work 169/792 vs 31/108; excess 175/507. Threshold 1% bracket 2113095/16384 to 264137/2048. Fifteen of 18 exact homogeneous cases violate 1%.
- Full independent construction: audit_response.py builds the Hessian by oriented curvature rows and flux cross blocks, cyclically permuted spin axes, QR and a direct generalized quotient. 90 cases by six weights; admissibility agrees exactly, worst excess discrepancies <=4.53e-14. Original first-run direct/Schur <=1.38e-13, direct/worst force <=1.16e-13, relative solve residual <=5.32e-13.
- Post-hoc largest observed case: real adjoint matrices are rational. Exact PSD/rank of A_1 + 83/9 I, horizontal two-dimensional kernel, mu=-92/9. Exact PSD tests on gauge Schur criterion enclose excess (1.53058104,1.53058105). The rational load in independent-audit.json is exactly horizontal. Exact work values divided by its exact squared norm are approximately 0.027816401159014754 and 0.07039165743928191. The vector's quotient is within the same enclosure. Only this case is certified at that tolerance bracket; the maximum across the continuous box is not estimated by this calculation.
- Independent load replay: verify_load.py uses the exact H,G from the adjoint assembly, but solves the ambient 36-dimensional saddle system using Fraction elimination and the full 27-dimensional shifted penalized system separately. Both exact residuals vanish and the original rational work values match identically; load-replay.json.
- Uniform tail: audit_tail.py symbolically differentiates energy in nine independent real variables and checks HG=[grad E,.] in all 90 independently built problems (maximum relative Frobenius residual 5.10e-15). Checks the operator-norm coupling and tail bound. Analytic proof in draft uses prior floor, Casimir and curvature bracket identities. The crude constants (sigma>1/69; grad<350) hold for every background in D and all nonnegative j, not merely the panel.
- Toy counterexample: same exact simple floor and fixed spectral gap, yet excess grows without bound as L grows. Exact constraints/augmentation retained gives no such response error.
- Original control set: no gauge, uncoupled, synthetic 2x2 (including inadmissible shifts), flat and half-background round controls in three sectors. Frozen gates all pass.

## Independent review response

The independent review of commit c332028d reports reproducing the 90 floors
and all Table 1 entries from the manuscript formulas without the archived
builders, the rational homogeneous witness, the adjoint case, and the
threshold ranges. The reviewer also checked the proofs, source archive,
8-page build and hashes. The review found no mathematical corrections
required. The follow-up revision adds:

- Explicit provenance for the locally frozen registration, while preserving
  that original file's pre-run wording and bytes.
- Numerical scale of Theorem 3.2. For epsilon=1 and delta=1/100, the
  sufficient weight from the crude constants is
  1 + 69^2(101*350^2*69^2 - 1) = 280448954567740.
  At alpha=1, using the full-box gradient bound and Casimir lower bound,
  the resulting rho upper estimate is <1 for j>=1123 and <1/101
  for j>=11139. Both integer cutoffs were checked by squaring positive
  square-root expressions with exact integers; these are conservative
  analytic cutoffs, not the first passing sectors or new numerical runs.
- Unambiguous notation for covariant derivative, ambient load and gauge
  group element, status/MSC labels, and the published one-loop citation
  (JHEP 08 (2020) 024), plus a direct link to the earlier living manuscript.
- The author confirmed no funding and no competing interests before deposit.
  The final manuscript uses the same declarations as the earlier papers.
  The equation numbers for Suzuki are explicitly from the arXiv edition.
  No research computation or registered result was changed.

## Discrepancies and repair log

- First independent audit invocation encountered a receipt-schema KeyError
  in preliminary inspection; no data changed. Correctly keyed numeric.json
  by exact t,x,y,j. The first audit run reached its exact adjoint check
  after numerical comparisons, then stopped on a SymPy immutable matrix
  slice assignment. Changed the audit's accumulator to a mutable matrix,
  reran from start; all checks passed. No first-run research receipts or
  registration were modified. These are post-hoc audit changes, not
  a change in the original experimental protocol.
- First exact witness script used a rounded numerical extremizer purely
  to propose the load. All conclusions about that proposed load and
  the enclosing matrix tests were made with exact rational replay.
- Case-level percentage 153.058104% is a worst-load **work excess**, not
  displacement component error, typical error, gain in energy over time,
  uncertainty, flight or a global maximizer. Unit penalty recovers the
  lowest sector eigenvalue, not every eigenvalue or eigenvector.
- A larger alpha can worsen solve conditioning. The all-sector bound
  assumes a fixed shift gap epsilon>0 and inherited box floor; neither
  gives a penalty recommendation for arbitrary fields, mesh levels or poles.

## Reproduce locally

From a scratch copy of this folder (Python with numpy, scipy, sympy, matplotlib),
first rename the archived verification.json to verification-original.json
outside the scratch folder. The verifier intentionally refuses to overwrite
an existing verification.json. Compare the reproduced mathematical fields
with the archived receipt; its hash inventory includes the files available
at replay time and can therefore have additional entries.

    python -B verify_receipts.py
    python -B audit_response.py
    python -B audit_tail.py
    python -B verify_load.py
    python -B figure.py
    pdflatex -interaction=nonstopmode -halt-on-error paper.tex
    pdflatex -interaction=nonstopmode -halt-on-error paper.tex

The first run is in run.log; do not use run_response.py to overwrite it.
The audit programs reproduce their own post-hoc receipts. Use scratch
copies when verifying archived byte hashes. The draft is not a deposit
package and has not received external review.
