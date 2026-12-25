# What the Passage Remembers | Verification record

24 December 2026. Comparison edition: [c81ebc35](https://github.com/nurdymuny/gigi/commit/c81ebc359b0f33f9d4e07ae7d3913a4a3ec16fc1).
These checks concern the manuscript and its existing records. No new instances,
searches or solver trials enter the paper. The archive is unchanged.

## Two terminal conventions (pp. 49-50)

Read the first table by columns and the second by rows. Decode each digit
in the second table separately as a three-bit word, retaining leading zeroes.
A vertex is a pair (marker, word). Within a marker the XOR of consecutive
words must be 1, 2 or 4. Between markers the word must be unchanged and the
marker must increase by one. At markers 1, 3, 5, 7 check X=0, Z=1, Y=0, Z=0
respectively. The terminal sets are the Z=0 words at marker 0 and all the
allowed words at marker 7.

| Omitted start | Starts in table order | Edges before closing | Distinct vertices | Internal terminals |
| --- | --- | --- | ---: | --- |
| 10 | 00, 01, 11 | 9, 13, 13 | 38 | 7:100 |
| 00 | 01, 10, 11 | 15, 13, 13 | 44 | none |

Both tables were decoded from the typeset PDF. Each path ends with its
starting word; no vertex occurs twice in either packing. The first agrees
with the saved four-turn packing in section 2 of `pairing_ilp.log`. The
second is an independent witness, not a transcription of the alternative
packing in section 3 of that log. The lower bound comes from the forced
full return, not from failure to find a packing. The stricter check here
is for the four-turn example, not a claim about every construction.

## Eight imported figures

Extract the snapshot as in [the edition guide](README.md). In its
`docs/research/sat-hessian-rewrites/how-wide/` directory the input
archive, check script and protocol match the three digests in
`data/receipt.json`; all 14 output CSV digests match. In a scratch copy
with `plots.py` and `data/`, run `python -I plots.py` with the archived
versions of Matplotlib (3.10.8) and NumPy (2.4.0). All eight regenerated
PDFs matched the corresponding files in this edition's `figures/` by
SHA-256. The embedded drawings made directly in TeX are separate.

| Figure file | Data and cross-check |
| --- | --- |
| midpoint | D1, seed 631701: six solutions. The six recorded route masks agree with the path in the input file. The counts on the printed route are 0, 0, 0, 0, 1, 0. The solution at distance four is 3470, not the route mask 3498. |
| partitions | D2: 44 recorded levels, including four empty rows. In 26 rows intersection alone gives a different partition. Empty rows are not missing budgets. |
| transport | Seven completed endpoint records; the eighth (2000, seed 2, A) reached its cap. The 341 and 486 incident-edge rows have minimum widths 11 and 25, against requirements 2 and 4. Endpoints are shared. |
| capacity | For s=2 through 8 the seven capacities and cut sizes are 2, 4, 8, 16, 32, 64, 128. The rounded lower bounds are 1, 2, 3, 4, 7, 13, 24. The one-edge control is separate. |
| switches | At d=8 the masks 0, 3, 15, 63, 255 give 1, 4, 16, 64, 256 crossings. These are masks, not counts of disabled bits. |
| witnesses | 909 size rows: 831 minima of zero and 78 of one. The shell display uses 791 noncentral occurrences, not independent samples. |
| walks | D3: 11 completed walks in 12 logs, 11,842 steps in total. The plotted minimum is divided by n; the peak is a count. |
| cores | D3: 10 completed pairs in 11 logs, including one close pair. The three core fractions use the number of changed forced variables as denominator, not n or the total distance. |

Checks against the inputs used the saved D1 path and listed masks, all
44 D2 levels and the seven available endpoint counts, and the logged
fields in the 12 walk and 11 pair files. The greedy set size in
`faces.csv` is the first reported size, not the smaller of two. In both
D3 series the unsolved case is (1000, index 3). No missing values were
imputed. Regenerating a plot checks transcription and rendering, not the
original sampling procedure or a high-probability limit.

## Limiting arguments (Parts IV and V)

- In IV.6 the two half lengths differ by at most two. With d of order
  r^(1/3), the position saving w d^(-1/3) has order r^(8/9), larger than
  both the block rounding cost and the short-circuit allowance of order
  r^(2/3). The excluded word fractions tend to zero. The matching
  lower bound is for the two-phase restriction.
- In V.6-8, M=2^24, d=2^32, D=2^56, K=2^57 and L=512. The wrap check is
  68(M/2-1) < d/2-L. The lower estimate for the mean gain is
  `3(M/2-1)/(1024 * 9 * 2)` > 1300. It uses linearity of expectation,
  not independent cells.
- For c=9 and 18 the remainders of K modulo c+1 are 2 and 8. The ceilings
  of epsilon times D are 11 and 77 respectively. In both cases the
  second-stage supply limit cD+400 exceeds the required ceiling; the
  first-stage target is less than cD+600, below the mean. D is fixed
  before r tends to infinity.
- The eighth-moment count uses independent groups within each sum.
  A centered index appearing once contributes zero, leaving at most four
  distinct indices. The union bound over batches is O(r/W^5), tending
  to zero for W of order r^(1/3); independence across batches is not
  needed. This is an asymptotic argument, not a practical size estimate.

## Citation scope

- [Živaljević, Theorem 3.2](https://arxiv.org/pdf/math/0510204#page=7):
  the cube-boundary group is prior work. III.4.3 distinguishes its
  realization by forced paths from the criterion for equal lap readings.
- [Beneš](https://doi.org/10.1002/j.1538-7305.1964.tb04103.x) concerns
  rearrangeable networks. [Baudon, Fertin and Havel](https://dept-info.labri.fr/~baudon/Articles/PermutationsHn-versionDAM.pdf)
  use directed arc-disjoint routing. Neither comparison takes the place
  of a vertex-disjoint construction in the stated graph.
- [Hirahara and Ohsaka, section 1](https://arxiv.org/pdf/2508.00276#page=2):
  for fixed satisfying endpoints, minimizing peak failures is equivalent
  to maximizing the minimum satisfied fraction for the same formula.
  For [McDiarmid](https://doi.org/10.1017/CBO9781107359949.008) the
  one-sided normalization was checked against [Theorem 1 of these lecture notes](https://www.cs.cmu.edu/~ninamf/ML11/lect1117.pdf#page=2).
- [Achlioptas and Molloy, abstract](https://www.cs.toronto.edu/~molloy/webpapers/xorrsa.pdf)
  concerns Hamming separation, not a lower bound on simultaneous failures.
  [Pippenger](https://doi.org/10.1137/0206022) concerns unpaired connectivity.
  The dichotomy results of [Bulatov](https://arxiv.org/abs/1703.03021) and
  [Zhuk](https://arxiv.org/abs/1704.01914) concern fixed finite constraint
  languages, not an average-case conclusion.

These are checks of the cited statements, not a new priority claim or
an independent proof of each reference. The network comparisons use the
available abstracts for Beneš and Pippenger. The bounded-differences
check uses the lecture statement, not the full book chapter.
