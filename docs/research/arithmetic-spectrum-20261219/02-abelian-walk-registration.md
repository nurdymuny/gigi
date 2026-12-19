# Exact walk-count certificate for all arithmetic sectors

Second private registration, December 19, 2026, after initial finite-model audit. First audit is scored; this is an independent replay of its already observed counts, not a blind prediction of new data. No shared repo changes.

## Question

Can the GIGI big-integer walk-counting kernel certify the Ramanujan violation counts on the pinned graphs without a floating eigensolver, character enumeration or evaluating roots of unity? The earlier moments only bounded counts; this check reconstructs an exact block characteristic polynomial from sufficiently many moments. The method is exact Newton identities plus real-rooted polynomial sign variation, not a claimed new general identity.

## Input and gates

- Keep the four original N and generator sets from registration.md. Drop the trivial CRT factor modulo 2 from the support indexing (its group has order one). For every subset B, project all original generators to the units modulo the product of primes in B. Crucially keep all multiplicities and loops. For B empty use the one-vertex group with d loops.
- W0: copy current GIGI `src/graph/walks.rs` byte for byte, SHA256 D3468783468FAB600F2E524A6681EEA941D2D673E3E3CA5D3672465342A4B824. It is a local worktree implementation, not asserted shipped or deployed. Build only a private small Rust adapter against this module, no server. Confirm source hash. The adapter must validate symmetric adjacency multiplicities and degree d on every quotient; use the module's `WeightedWalkGraph::counts_through` from identity to identity through 2 times the largest block dimension. The original generator design is not altered. No floating values are used.
- W1: compare every returned projected count, including length zero, against an independent modular-convolution integer implementation. Observe exact equality or refuse.
- W2: compute block dimension D_A=product(p-2) over primes in A (empty support dimension 1). Form exact block moments M_A(2j)=sum over B subset A of (-1)^(|A|-|B|) phi(N_B) W_B(2j). Exclude principal d and bipartite -d by identity and BFS parity, not character labels, checking the exact support of the parity character via CRT single-factor elements. For m remaining dimensions, use j=1,...,m to recover coefficients of the polynomial of squared nontrivial eigenvalues through Newton identities. Require integer divisibility at every coefficient. Shift by 4(d-1). Since the squared operator has a real spectrum, count positive, negative and zero roots with multiplicity via Descartes variation on the shifted polynomial and its reflection; require counts sum to m. Keep zero roots as exact boundaries. No eigenvalue approximations enter the calculation.
- W3: compare every support's certified counts to the initial independent exact-character audit after constructing them. Expect total violations 0,0,0,24 and exact matching support counts. For a fail gate, deliberately remove a projected generator multiplicity from a quotient in a private fixture; W1 must detect change at length 1 or 2. No silent fallback to original eigenvalue results.

## Scope

No claim of asymptotic Ramanujan for any larger graph or of an L-function zero theorem, no change to original record. If GIGI module build is unavailable, report blocker and don't count a baseline emulation as GIGI. Results will be recorded separately and only after the gates pass.
