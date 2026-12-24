# Do the two ends of a SAT path block each other?

**Protocol before computation.** This is a small, CPU-only test of a geometric certificate. No spectra, learning, optimization solver or cloud. I want to know whether constraints that look weak one endpoint at a time can force a higher barrier when both are retained. I will not treat a failure of a lower certificate as a cheap path.

## Measurement

Use 3-CNF with distinct variables within each clause. True is +1. With literal sign a_i let u_i=(1-a_i s_i)/2 on the cube [-1,1]^n, and E=sum_C (product of the three u_i)^2. K is the sum of absolute mixed Hessian entries over unordered pairs, divided by n, with absolute values taken **after** assembly. M is the infimum of the peak K over all absolutely continuous paths between specified satisfying corners. This is not a Hessian eigenvalue count.

For each pair, call it coherent when the sign product a_i a_j is the same in every occurrence. Give a clause weight w_C equal to the number of its coherent pairs. Keep clause indices distinct. For a Boolean vertex x record V(x), the number of failures, and Vw(x), the sum of their weights. On every flip path measure the largest vertex value, then minimize over all paths, including reversals. Call the two minima B and Bw. A coherent pair cannot cancel. Thresholding a polygonal path independently at levels in [-1/2,1/2] yields a single-flip walk almost surely. At a violated rounded clause each u_i is at least 1/4, so the corresponding absolute mixed entry is at least 1/256. This gives Bw/(256 n) <= M. Interpolating a minimizing Boolean path gives M <= 6B/n. These are bounds, not an exact continuous peak. A zero B gives a zero-cost path. Also record the old clean-clause bound, using weight 3 only for clauses with three unique pairs.

## Fixed construction and predictions

Use n=16 with indices modulo 16. The endpoints are all true and all false. For each i in 0..15 put A_i=(x_i OR NOT x_(i+1) OR NOT x_(i+3)). Use the same second set of unsigned triples (i,i+4,i+9) in all three variants. For each choice of offset r in (0,4,9), assign a negative literal at i+r and positive literals at its two partners. Call this family C_r. Use these three variants and A alone. Each combined formula is A AND C_r. For each variant also test C_r alone.

The two sets use disjoint pair distances {1,2,3} and {4,5,7}; all their pairs are unique. At the all-true endpoint A gives exactly one sole-true support per variable. At the other endpoint C_r supplies one per variable. Each row of C_r has two true literals at the first endpoint. The full comparison fixes the unsigned triples, clause order, variable degrees, and both designated endpoints, not necessarily the entire solution set. Report all solution counts.

Prediction 1: each one-sided minimum B is exactly 1. Prediction 2, the main test: at least one joint minimum exceeds both of its one-sided values. Prediction 3: the joint minima are not all equal under the anchor rotation. Keep a null if that prediction fails. Report the lower bound from the best full Hamming shell, max over levels of the minimum V on that layer, alongside the actual B. A shell is not presumed optimal.

## Controls

- Add two unused variables to the r=0 case and test the original endpoints with both extra signs reversed between them. B and Bw must be unchanged; the normalization changes from 16 to 18. Also test changing only the two unused coordinates, with predicted zero cost.
- Duplicate each clause of the r=0 case once. No clause is clean, but all pairs are coherent. Predict B doubles and Bw equals three times the new B. This is a representation control, not a new random model.
- Test the six mixed-sign clauses on three variables (all signs except all positive and all negative). Predict B=1, Bw=0 and no clean certificate. The known continuous peak is 1/6. This is a deliberate failure control for the sufficient lower certificate.

## Small random check

Use 12 independent formulas with n=12 and m=50, one for each Python 3.12 random.Random seed 631700 through 631711. Draw each triple by sorted sample(range(12),3), then use choice((-1,1)) independently in sorted order. Allow duplicates across clauses. No planting or redraws. Enumerate all solutions. For fewer than two, record no pair. Otherwise choose a maximum-distance pair, breaking ties by the lexicographically least increasing pair of integer masks (bit i denotes true). Record B, Bw, the clean bound, the best ordinary Hamming shell and all solution counts. This descriptive check is not a test of asymptotic behavior or a claim about the threshold. Do not select only positive examples.

## Checks and stop

Enumerate all Boolean vertices. Compute the minimum peak by a complete level-set connectivity sweep or minimax shortest path. Supply a path achieving each reported value and a closed reachable set at the preceding integer level, or the trivial zero lower bound. Independently verify every path, cut, score, and formula by a second implementation. Run once, retain any misses, stop on a mismatch. No changes of panel, no spectral analysis. This tests the discrete mechanism behind a continuous lower bound, not P versus NP.
