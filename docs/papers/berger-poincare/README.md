# Flat Holonomy and the Six-Mode Band on the Berger-Poincare Sphere

Working manuscript, 12 December 2026 (tag `flat-holonomy-v5`). The paper gives the explicit
round relative one-loop energies, the sharp six-mode interval, two
simple crossing brackets, and the classical instanton in the
homogeneous family, unique there for every squashing. The companion paper is in
`../poincare-floer`. Zenodo packaging is in `zenodo/`. The Stage 1 supplement adds computed local
curvatures of the fast-mode potential and separation checks in a
tube. The flat-connection classification is prior work. The paper
does not count all crossings or give a Stage 2 quantum spectrum.

## Reproduce

From this directory:

```text
python -m pip install python-flint==0.9.0 matplotlib==3.10.8 numpy==2.4.0 scipy==1.16.3
python verify_replay.py
python certify_brackets.py --receipt bracket-receipt.json
python make_figures.py
python make_valley_figure.py
python make_transverse_table.py
python make_balance_figure.py
pdflatex -interaction=nonstopmode -halt-on-error -jobname=flat-holonomy-berger-poincare paper.tex
pdflatex -interaction=nonstopmode -halt-on-error -jobname=flat-holonomy-berger-poincare paper.tex
```

The TeX source uses `../dgstyle.tex`. The certificate includes exact
integer character weights and round energies, finite-sum ball
arithmetic, and two analytic tail bounds. The elapsed seconds in a
new receipt can change. `BRACKET_SPEC.md` fixes the four checks.
`bracket-table.tex` rounds the four recorded enclosures outward.

## Stage 1 evidence

The [Stage 1 note](../../research/poincare-small-volume-stage1-2026-12-06.md)
records controls, numerical limitations and the coupling-scale issue.
The inputs below are under `../../../research/poincare-small-volume-20261206/`:

| Display or claim | Saved inputs |
| --- | --- |
| Valley plot and sample values | `stage1_plane.json` (657 rows), `stage1_conv.json`, `stage1_fiterr.json`. The left panel integrates only the reduced classical ODE; the right panel reads the saved one-loop values. |
| Transverse curvatures in the table | `stage1_offplane.json` (207 rows); control files `stage1_offplane_validate.json` and `stage1_offplane_check.json`. The table reads only the two wells at each of the nine sampled squashing values. |
| Reported separation radii | `p05_tube_cert.json`. The generator checks that each row passes the reported `rho > 1.3` cut. The source uses ball-arithmetic matrix residuals and padded floating-point norm reductions, not end-to-end directed rounding. The radius is in the Frobenius norm; the curvature controls use the kinetic norm. |
| Simplicity of the two bracketed crossings | `p06_cert.json`, including the corrected metric comparison `min(1,sqrt(t))*pi/5`. |

The table and figure commands reuse saved receipts and do not rerun the
tower sweep or the separation calculation. The paper keeps those
checks separate from Stage 2's untested wavefunction leakage criterion.

## Replay provenance

The original solver replay and the database import/readback are separate
from the new endpoint certificate. The files below were supplied by the
author; names and SHA-256 values identify the reviewed originals. The
replay ZIP does not contain the thirteen raw solver exports; its README
contains the rerun instructions. The GIGI receipt tests retrieval only.
The repository preserves the byte-for-byte solver summary as
`replay-source.json`. The public archive instead includes a pinned
`replay-public.json` with the 13 machine-specific command arrays removed;
all other fields, including the numerical data, are unchanged. The plotted rows and the analytic and certified
series are exported as CSV in `figures/`. The `upstream-replay.zip`
file is the unchanged supplied code bundle. `verify_replay.py` tests
all 26 stored offsets against its explicit-spectrum calculation,
without requiring the private Rust engine or contact with GIGI.
This test does not replace the endpoint certificate.
The archived field `six_shape_top` is not used in the band figure:
it stores the upper `m=0` branch, which is not the band top for
`t<1`. The figure computes all four branches.

| Original input | SHA-256 |
| --- | --- |
| `poincare-offsets-replay-2026-12-06.zip` | `4517c651388cdde37da731cd24b327e40ee69dcb5ec6fa56deb7a5018bc00952` |
| `poincare_offsets_receipt.json` | `f59b3ac065400b3f82006c6f069fec785633ed284bc912920249f74993f2196d` |
| `poincare_gigi_demo.json` | `95e46343e61bc180716d74868cb7cb35165fd425b55ef066b7b7c6f1c9289504` |

The release archive supplies the rerunnable bundle and the public receipt
projection. The paper credits the prior round and Berger spectra and
states the offsets and interval without a claim of priority. A census
of all crossings is a separate question. The 600-cell quotient is not
part of this paper.

## Public model, not a private mesh

The input is the continuum model `2I\SU(2)` with the standard
left-invariant Berger metric as in [Capoferri and Vassiliev, Appendix D](https://doi.org/10.1112/jlms.70431).
The deck group is the known quaternionic realization from
[Jadczyk, Table 1](https://arxiv.org/pdf/quant-ph/0608117#page=35)
and [Choi and Lee](https://doi.org/10.3390/sym10080326).
`public_model.py` rebuilds `model-2i.json` from those coordinates and
checks all 14,400 products exactly. The projection uses the round
Dirichlet domain and records its 119 half-space checks in
`figures/round-domain-projected.json`. Readers who want a public
triangulation of the same topology can use
[Regina's Poincare example](https://regina-normal.github.io/7.0/engine-docs/classregina_1_1Example_3_013_01_4.html);
the triangulation does not provide a metric and is not a solver input.
None of the figures uses physical measurements or invented
experimental data.
