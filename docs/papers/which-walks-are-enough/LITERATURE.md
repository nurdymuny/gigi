# Literature and claim boundaries

The manuscript treats the principal mathematical ingredients as imported
or elementary consequences of established theory. The contribution is the
exact finite arithmetic-graph comparison and implementation, not a
priority claim for Hankel, Christoffel or finite group Fourier methods.

| Source consulted | Closest relevant content | Role in this paper |
|---|---|---|
| Babai, [Spectra of Cayley graphs](https://doi.org/10.1016/0095-8956(79)90079-0), J. Combin. Theory Ser. B 27 (1979), 180–189; [primary text](https://www.sciencedirect.com/science/article/pii/0095895679900790/pdf) | Theorem 3.1, Eq. (3), printed pp. 182–183. | Gives the exact irreducible character-weighted word-sum formula, regular multiplicities, and characteristic-polynomial recovery from power sums. Proposition 2.1 is that formula with the words grouped by conjugacy class. |
| Lubotzky, Phillips, Sarnak, [Ramanujan graphs](https://doi.org/10.1007/BF02126799), Combinatorica 8 (1988), 261–277; [primary text](https://www.ma.huji.ac.il/~alexlub/PAPERS/ramanujan%20graphs/ramanujanGraphs.pdf#page=1) | Definition 1.1; equation (2.1); Proposition 3.3; Theorem 4.1; trace formula (4.1). | Original quaternion generator sets, correct determinant branch, known baseline theorem. Validating four original examples is a control, not a discovery of LPS. |
| Davidoff, Sarnak, Valette, [Elementary Number Theory, Group Theory, and Ramanujan Graphs](https://doi.org/10.1017/CBO9780511615825), LMS Student Texts 55 (2003), [text](https://math.bme.hu/~gabor/oktatas/SztoM/DavidoffSarnakValette.pdf) | Chs. 3–4, especially §4.2. | Standard textbook background for PSL(2,q) and construction of the LPS family. |
| Serre, [Linear Representations of Finite Groups](https://doi.org/10.1007/978-1-4684-9458-7), GTM 42 (1977) | Character orthogonality, regular multiplicity, central decomposition. | Algebra needed for the class-weighted traces and exact summed multiplicities. The character tables here are reconstructed from integral center matrices, then checked. |
| Plaza, [Representation Theory Methods in Extremal Combinatorics](https://udspace.udel.edu/server/api/core/bitstreams/a1384905-fca7-4229-aa00-8598a7490809/content#page=28), Delaware PhD thesis (2016), §2.4, Table 2.1 | PGL(2,q) character values and the split/nonsplit principal and cuspidal naming conventions. | Independent 225-entry and 361-entry checks in real cyclotomic fields, after the sector labels were constructed from the center. |
| Lasserre, [Bounding the support of a measure from its marginal moments](https://arxiv.org/pdf/1011.0138), 2010, §2, Prop. 3.2 | Hankel and localizing matrices, support restrictions, nested generalized-eigenvalue bounds. | The non-PSD localizing failure certificate and the short moment-pencil lower estimate are standard finite counting-measure specializations. |
| Curto and Fialkow, [Recursiveness, positivity, and truncated moment problems](https://hjm.math.uzh.ch/v017n4/0603CURTO.pdf), Houston J. Math. 17 (1991), 603–635 | Lemma 3.7, printed p. 617; Theorem 3.10, pp. 620–621. | The zero squared-polynomial norm forces support in the polynomial's zero set; recurrence and rank determine the singular finite support. Lemma 3.2 is the elementary known-counting-measure case. |
| Pauwels, Putinar, Lasserre, [Data analysis from empirical moments and the Christoffel function](https://doi.org/10.1007/s10208-020-09451-2), Found. Comput. Math. 21 (2021), 243–273; [accepted preprint](https://arxiv.org/pdf/1810.08480), Eq. (2), Lemmas 1–3 | Variational minimizer with value 1 at a point; Christoffel kernel relation; singular moment matrices and vanishing squared-polynomial moments. | The normalized optimizer is established. The manuscript explicitly tests strict positivity beyond the fixed threshold before declaring safety; it does not assume the unconstrained minimizer meets this condition. |
| Barreras, Hayhoe, Hassani, Preciado, [Measure-theoretic bounds on the spectral radius of graphs from walks](https://doi.org/10.1016/j.laa.2021.04.023), Linear Algebra Appl. 625 (2021), 126–145; [author text](https://arxiv.org/pdf/1911.05169), §§3–4, Lemma 16, Cor. 17–18, Thm. 21 | Graph walk spectral measures, lower moment bounds and upper bounds by removing an atom of known weight from the moment matrix. | Particularly close prior art: the polynomial safe witness is a direct way to separate the necessary atom-removal PSD inequality for every squared root past the threshold. The paper does not claim to improve their full hierarchy. Its empirical comparison is against the explicitly registered power/localizing rule. |

The certificate uses the *counting* spectral measure (each root's
multiplicity counts as an integer weight). In this normalization
`H - z(y) z(y)^T` is PSD if (y) is a root. A normalized spectral
measure has a different atom weight. The paper's bound on the number
of violations follows by summing nonnegative polynomial squares and
does not hold unchanged under normalization. The shifted coefficient
signs are a sufficient tail test, not a necessary condition and not
an asserted optimal upper-bound hierarchy. The full atom-removal test
for positive definite `H` is `z(y)^T H^(-1) z(y) <= 1` at each
actual squared root. Testing strict violation for every `y > T`
dominates the restricted polynomial witness by Cauchy–Schwarz. A
positive-half-line polynomial root count and a sign check suffice to
verify it in exact arithmetic. No additional walks are needed, but
its computational cost and empirical coverage were not evaluated in
the registered study. The comparison with the registered power-sum
and localizing rule therefore remains unchanged.

The earlier Davis arithmetic study is cited by its public
[Zenodo metadata](https://doi.org/10.5281/zenodo.18675952); the original
December revisit explicitly distinguishes the local February 9
manuscript from the restricted deposited files. The new paper relies
on the finite, pinned December receipts. It makes no claim to have
identified the graph spectrum with global (L)-function zeros or to
have advanced or verified the Riemann hypothesis.

The sources above establish relevant closest-method precedents, not
an exhaustive priority search. A future journal submission can ask a
referee specifically about the arithmetic class-resolved application
and held-out sequential certificate design. No new numerical study is
necessary for the present teaching example.
