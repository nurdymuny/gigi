# Where the Doubling Comes From

[Proof note](paper.pdf) · [TeX](paper.tex) · [How Wide Is a Way Out?](../how-wide/paper.pdf) · [Evidence guide](../how-wide/README.md)

When I let one more bit through, I saw the number of disjoint paths double. By the last overlap I had replaced every free bit I started with. What had carried the choice across?

## The recorded chains

In the prescribed chain with $s$ free bits per face, the first overlap has $2^{s-1}$ corners. The exchange in Figure 2 fills that cut. At full capacity it also forces the slot map $y=1-x$ bit by bit between first hits of the first and last overlaps. This is not a rule for arbitrary endpoints or paths in the original formula.

For the full packing, the two rounds of zero forcing at each turn give spanning chains with endpoint sets $H_1$ and $H_s$. [Ferrero et al., Theorem 2.10 and Corollary 2.12](https://emis.de/ft/31424#page=8) give a second proof of uniqueness in the middle. The incomplete-packing loss bound in Theorem 3.1 needs a separate argument. At full capacity the path-length polynomial between the two overlaps is $(1+z^2)^{s-1}$. The coefficient of $z^{2j}$ counts paths taking $2j$ steps there, not across the entire graph. At $s=8$ the counts are 1, 7, 21, 35, 35, 21, 7, 1.

The seven stored packings have 254 paths and 1,538 turns, split evenly between stationary turns and two-step detours. The power of two and the label and length checks were retrospective. The [initial plan](../how-wide/protocol.md) and [capacity follow-up](../how-wide/follow-up.md) record what I asked before measuring. There is no new sample here.

## Larger faces at density 4.2

Theorem 4.1 is deterministic. If a chain has the stated overlaps or matchings and enough spare directions, the capacity between disjoint $s$-dimensional terminal subfaces is $2^s$. Protecting the terminals changes the cut question. When no edge directly joins the terminal sets, Corollary 6.1 allows each terminal corner to be used $t$ times, with distinct interior vertices and no prescribed pairing. This is not a guarantee that every chosen pairing is possible. [What Comes Back?](../what-comes-back/paper.pdf) gives both a counterexample and a sufficient condition for prescribed routing.

Theorem 7.1 uses the uniform inputs of [Lemma 2.3](../how-wide/paper.pdf) to supply the extra directions asymptotically. The conclusion is conditional on connection, not on a conjectured barrier. It neither proves nor excludes separation at 4.2. The finite chain measurements do not test the enlarged-face theorem.

## Added after review

The revised note adds:

- Proposition 3.2: any facet-exchange chain is rigid, and its forced map is a signed relabeling of coordinates;
- the conserved charges $Q_i=X_{i+1}(1-Y_i)$, and zero forcing from the first overlap, which reproduces the forced routes;
- an exact check that *every* maximum packing of the seven recorded graphs has the same middle;
- Corollary 7.2: at density 4.2 for the stated disjoint faces and budgets, capacity is zero below the actual barrier $B(a,b)$ and full starting at $B(a,b)$. A conjectured lower bound $cn$ does not locate that threshold;
- the sizes at which the asymptotic conditions first hold;
- three labeled conjectures, one of them toward P versus NP.

The checks are in [research/sat-doubling-review-20261224](../../../../research/sat-doubling-review-20261224/README.md). The witness counts and closure classes come from [Counting Witnesses at k = 3](../witness-count-k3-2026-12-24.md).

## Reading the evidence

From this directory, with Node.js 20 or later:

    node read-paths.mjs

The reader checks the digest of the original [path records](../how-wide/data/supplement/chains.json), then reads the full paths and checks disjointness, overlap hits, turns, complements and histograms. It does not search for routes. The [capacity table](../how-wide/data/supplement/chains.csv) also gives the one-edge control. The [Davis-Wilson receipt](dc_gigi_double_cover_receipt.json) is a separate rotation example, not evidence that the assignment graph is a double cover.

Build paper.tex twice with PDFLaTeX from this directory using the adjacent how-wide style file. SHA256SUMS pins the note, this guide, the reader and its shared inputs.
