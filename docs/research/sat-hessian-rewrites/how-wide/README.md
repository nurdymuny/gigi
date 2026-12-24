# How Wide Is a Way Out? | Evidence edition

Start with paper.pdf. Page 2 shows the six real solutions; page 8 gives the controlled
capacity result; page 16 states the remaining probabilistic gap. The finite data
do not establish a macroscopic barrier in random 3-SAT.

The companion [Where the Doubling Comes From](../doubling/README.md) gives the
forced label map, the length distribution and a full-capacity theorem for
larger faces. It uses the same stored paths. The restricted graph on page 8
and the enlarged graph in the companion are different.

## Added after review

Section 8.2 now reports the closure classes of the distant pairs, and Section 9 examines the missing estimate. Both draw on the exploratory study [Counting Witnesses at k = 3](../witness-count-k3-2026-12-24.md); the scale remark draws on [effective_size.py](../../../../research/sat-doubling-review-20261224/effective_size.py). They are additions to the evidence edition, not part of its registered checks.

## Reproduction

Use Python 3.12.10 with requirements.txt in an environment with the listed packages.
No network or search service is used. From this directory:

    python -B verify.py
    python -B verify.py --replay

The first check verifies the SHA-256 manifest, table totals and each saved path/cut
certificate using the unsplit graph without running maximum flow. The optional replay
works in a temporary directory, regenerating results from inputs.zip, not from data/.
It checks exact bytes of data and figure PDFs on the recorded environment; a different
font stack or package build may change PDF encoding. No PDFLaTeX is needed for these
two checks. To typeset the article, use PDFLaTeX with newpx and TikZ twice:

    pdflatex -halt-on-error -interaction=nonstopmode paper.tex
    pdflatex -halt-on-error -interaction=nonstopmode paper.tex

The supplied pages are already typeset. TeX metadata can change between builds.
SHA256SUMS covers the evidence edition, excluding itself and Git attributes. Keep line endings intact.
The plan hashes provide local integrity, not independently timestamped registration.

## Order and provenance

- D1 and D2 are existing data from registered studies. D3 is later exploratory work.
  inputs.zip contains their selected raw records from commit 452f2a8b736cb2c53e83701af7ddd6aa63dd218c.
  The two JSON files match the Git blobs byte for byte. The 23 text logs match
  after converting the Git blobs from LF to CRLF. Use the supplied archive to
  preserve the pinned input hash.
  The original study notes, registration, source and results are linked in Appendix A.
- protocol.md came before the new local finite checks on those known records. check.py
  writes the first data tables, including negative controls. original-check.log is the
  initial console output. It does not represent independent peer validation.
- follow-up.md came after the first checks and before the separate capacity measurement.
  capacity.py generates those certificates via NetworkX Dinitz on a vertex-split graph.
  Its proof of optimality is a list of simple disjoint paths plus an equally large
  vertex separator. End-face vertices have capacity one, like all other vertices.
- The exact power of two was noticed after measuring. routes.py checks the subsequent
  closed-form construction against each unsplit graph. The figure generator plots
  only preserved data or explicit consequences of the construction.
- The large walk sample, endpoint sample and paired core subset are not interchangeable.
  There was no new endpoint search, no replacement for a capped result, no new random
  population and no spectral experiment. No independence is assumed across sizes,
  corners, edges, references or budgets within a formula.

## Data map (under data/)

- midpoint.csv: graph components, ordinary path and failed-clause counts, seed 631701.
  Mask bit zero corresponds to variable one. Binary labels in the figure use 12 bits.
- registered.csv: fixture and k (failure budget), original component and maximal-cube
  counts, intersection-only components, label equality and low population. The same
  field refers only to the intersection-only control; see the D2 source for the
  separate one-conflict assertion. Empty levels are retained.
- bounds.csv: interval enclosures, sense and decision thresholds. cube.csv: exhaustive
  subset count and smallest outside vertex boundary among densities in [1/4,3/4].
  dag.csv: all forward-edge subsets for each number of vertices, then every size.
- endpoints.csv: prior single moves, greedy dimensions and endpoint search flips.
  transport.csv: one row per incident satisfying flip. Pivot is one-based. Left and
  right are minimum consecutive retained intersections on the respective priority
  paths, common excludes the pivot neighborhood, min_width takes the least of the
  three, and passed compares to s. The priority variates are 64-bit integers with
  index tie breaking. Skipping changes outside Q is exact because retention ignores them.
- census.csv: all twelve small cases at three budgets, including cases without solutions.
  sizes.csv: positive sizes only, one row per reference/budget/j; M is largest reachable
  core size, sources the minimum at exactly j changed forced bits, cap the theoretical
  source allowance. dim is the chosen face dimension. shells.csv: t changed free bits,
  delta the change in unprotected sources, corners the count including repeats.
- switches.csv: dimension d, disabled bit mask, its popcount b, number of parallel
  edges and number crossing the threshold. Test construction, not random instances.
- faces.csv: single moves, first greedy size, common and added directions, length,
  peak failures and minimum common directions. auxv.csv: fractional distance,
  number W of changed forced variables and proportions of W under three definitions.
  The file column identifies the exact archived log, including unsolved cases.
- identity.csv: exact left and right sides and a negative control without normalization.
- supplement/chains.csv: s, graph order, edge count, rounded lower bound, measured
  full and restricted capacities. chains.json: one-based direction map and paths/cuts.
  For dimension s, bit positions 0 through s-1 encode X, the next s encode Y, then
  entrance and exit, all relative to the D2 mask. routes.csv is the post hoc check.
