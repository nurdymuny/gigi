# Where the Edge Meets the Face

Draft version 0.1, December 2026. This standalone manuscript combines
the two registered helicity studies without any additional scientific
computation. Its scope is real periodic Abelian cochains, not a
fluid time integrator or non-Abelian gauge action.

* paper.tex: editable source, using the common ../dgstyle.tex.
* paper.pdf: review copy.
* make_figures.py: reads and verifies the saved centered-study receipt
  and draws the comparison figure only.
* EVIDENCE.md: source pins, literature comparison and verification guide.

Build from this directory with pdflatex paper.tex twice. The figure
is already included; python -B make_figures.py regenerates it from
the archived receipt (matplotlib required).

Both preceding studies remain unchanged in their original directories.
No production change or release is included.
