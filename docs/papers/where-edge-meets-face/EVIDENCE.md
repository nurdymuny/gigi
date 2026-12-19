# Evidence and literature notes

## Pinned record

| Stage | Git commit |
| --- | --- |
| Original kernel and integration tests | ff87d8e484c922050f43a896e669f83d010c9db4 |
| First registration | 4ac7035108c7bb9d222bb2f2a043bb502f09f3b0 |
| First frozen runner | e688ad1e4193a0f9c21fa29573de39337cfe5b77 |
| First results | 3eb9cdb15d1c8f1084f91c88bd9d524736cfb8e8 |
| Centered registration | 435be572c783996f37de94be4cc755c6e146ec41 |
| Centered frozen runner | cbc7494b5431ee971dadbf5e56ab356dc476e5ae |
| Centered results | 2368bd5e262d343468918a74c97d542a1b3d4904 |

The original kernel has blob ID 0f0bb32a01c0190d4b7a822e84b39808901e7daa.
The original GIGI kernel, historical tests, registrations, runners and
receipt files are not changed by this paper.

## Source of each numerical statement

* Historical ABC and handedness anchors: first study receipts/study.json,
  field historical, and the native rows and R0 test logs.
* Exact counterexample, dense tables and first incidence counts:
  first study fields planted, dense, matrices; second study
  field integers for the two centered placements and mutant.
* First oblique wave: first study smooth.rows and second study
  oblique. The latter retains the old original/head/backward reads
  as well as C8/C64, with formula and gauge checks.
* New orientation control: second study no-head-phase.
* Refinement factors: first study smooth.shifted_error_reductions;
  second study C2_reductions.
* Cross-language comparison: each packet's receipts/native-comparison.json.
  These include six exact integer rows each; the other rows are numerical.

Read-only archive verification commands from the repository root:

    python -B research/helicity-pairing-20261219/verify_receipts.py
    python -B research/helicity-centered-20261219/verify_receipts.py

These check five and three receipt hashes respectively, gate summaries
and archived comparisons. They do not repeat the experiments.

## Prior art

* H. K. Moffatt, J. Fluid Mech. 35 (1969) 117-129,
  [DOI](https://doi.org/10.1017/S0022112069000991).
  Original helicity/linkage context; the paper here makes no claim
  about new helicity conservation or flow dynamics.
* C. Di Bartolo, J. Grau, L. Leal,
  [arXiv:1210.4716](https://arxiv.org/abs/1210.4716) (2012),
  mimetic differential forms and the lattice Abelian Chern-Simons
  functional. Background, not equivalence of a specific stencil.
* D. G. Figueroa, M. Shaposhnikov,
  [arXiv full text](https://arxiv.org/pdf/1705.09629),
  [DOI](https://doi.org/10.1016/j.nuclphysb.2017.12.001).
  Section 4, Eqs. (4.3), (4.5), (4.10), and Section 5,
  Eq. (5.12). Their spatial eight-face average is the positive C8
  filter; moving the two-edge average of the same-time product to
  their four-face average yields the same integrated spatial pairing
  after converting point-scaled fields to integral cochains.
  Initial constant, normalization and time-evolution conclusions
  are outside this comparison.
* B. Zhang, Phys. Rev. D 105 (2022) 014507,
  [article](https://doi.org/10.1103/PhysRevD.105.014507),
  [full text](https://arxiv.org/pdf/2109.13411).
  Section II, Eqs. (2)-(4), Figure 1, and Section III.
  Relabeling the face summation in C8 gives exactly Zhang's
  eight-edge average normal to each plaquette. The paper credits
  this identity, including the factor k/(4 pi) in the prior action
  which is absent from the helicity normalization.

The positive centered stencil is established prior art, not a novel
construction. The audit, planted failure of the original GIGI read,
compatible translation proof, single-wave transfer comparison, signed
interpolation and registered controls are presented without a
priority claim for standard stencils.

## Manuscript verification

Both prior packet verifiers passed: eight receipt hashes in total,
the original 13 integration tests in the archived record, and the
20 and 18 native comparison rows. Sixteen printed data-table rows
were checked against the corresponding JSON records at their
stated precision. The plot regenerated directly from the
hash-checked centered receipt. No research computation was repeated.

The PDF was built with two pdfLaTeX passes in a scratch output
directory: ten letter-size pages, no warnings, no overfull or
underfull boxes, no unresolved citations or cross-references.
All pages were rendered and inspected. The review PDF SHA-256 is
fc11ad4111b5f264c88a2bb540483cebbf55ec41bc3d739cc2388e85a92958df.
