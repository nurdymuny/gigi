# What Comes Back?

[Paper](paper.pdf) | [LaTeX](paper.tex) | [Where the Doubling Comes From](../doubling/paper.pdf) | [How Wide Is a Way Out?](../how-wide/paper.pdf)

Four people cross a starting line again after 16, 18, 18 and 20 steps. Did they return to their own corners? I can give the same record for two circuits where the answers are opposite.

## Reading the proofs

- Sections 1 to 3: the cut fixes the two sets of ports. The closing edges preserve the data word. Vertex-disjointness forces the exchange inside the circuit.
- Theorem 4.1: the lengths agree separately for each starting corner. In a second construction they agree on every lap. The return permutation still distinguishes the circuits.
- Theorem 5.1 and Corollary 5.2: count the total number of changed bits when paths are missing. The capacity losses for undoing the full complement are necessary bounds, not claimed to be sharp.
- Theorem 6.1 and Proposition 6.2: unspecified and prescribed pairings are different. The sufficient condition uses a common ambient cube. The single-cube example rules out an unconditional upgrade from full capacity.
- Corollary 9.1: the application uses the chain in the proof of [Theorem 7.1 at a07a678b](https://github.com/nurdymuny/gigi/blob/a07a678b/docs/research/sat-hessian-rewrites/doubling/paper.pdf), not the capacity count alone. The result is asymptotic and conditional on connection. The actual barrier need not equal a proposed lower bound.

## Provenance and build

The examples are exact constructions. There are no new instances or experimental measurements. The earlier [archived paths](../how-wide/data/supplement/chains.json) concern an open chain, not either closed circuit.

Run `pdflatex -halt-on-error paper.tex` twice from this directory. All figures are in the source. The [manifest](SHA256SUMS) pins the local files, the shared style and the two companion PDFs.
