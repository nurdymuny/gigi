# A single violation can move between two isolated solutions

The registered joint-support prediction failed. That failure supplies a useful exact example. The best flip paths in all three combined formulas require only one violated clause at a time. In one of them there are just two satisfying assignments. The low cost is not a consequence of having many intermediate solutions.

## Registered results

The two endpoint assignments were all true and all false. The table gives the exact minimum of the peak Boolean violation count, not a numerical estimate of a continuous curvature peak.

| Formula | Solutions | Best ordinary shell | B | Bw | Clean weighted peak |
|---|---:|---:|---:|---:|---:|
| A | 4,674 | 1 | 1 | 3 | 3 |
| C0 | 5,216 | 1 | 1 | 3 | 3 |
| C4 | 5,216 | 1 | 1 | 3 | 3 |
| C9 | 5,314 | 1 | 1 | 3 | 3 |
| A and C0 | 226 | 1 | 1 | 3 | 3 |
| A and C4 | 98 | 1 | 1 | 3 | 3 |
| A and C9 | 2 | 1 | 1 | 3 | 3 |
| A and C0, two unused variables, all flipped | 904 | 1 | 1 | 3 | 3 |
| Same, only unused variables flipped | 904 | 0 | 0 | 0 | 0 |
| A and C0, duplicated clauses | 226 | 2 | 2 | 6 | 0 |
| Six mixed clauses | 2 | 1 | 1 | 0 | 0 |

Prediction 1 passed. Predictions 2 and 3 failed. The support rotation changed the number of solutions, but did not change the peak. The unused-coordinate, duplication and mixed-sign controls all passed. Coherence retains the duplicated contributions that the clean-only bound discards. In the six mixed clauses the coherent test sees nothing, despite a strictly positive continuous peak. Zero lower bound is not a zero path.

In the 12 independent n=12, m=50 samples, four had no solution and two had just one. Of the six eligible maximum-distance pairs, three had B=0 and three had B=1. Only one of the latter had positive Bw; none had positive clean weight. Seed 631701 has best shell zero and B=1. Every distance level contains a solution, but no satisfying walk connects the selected endpoints. This distinguishes the shell from an actual separator. The small panel is descriptive only and does not establish a random-ensemble limit.

## Why the continuous bound is valid

For a clause with signs a_i and factors u_i=(1-a_i s_i)/2, the contribution to the ij entry is a_i a_j u_i u_j u_k^2. If all occurrences of that pair have the same sign product, they add in absolute value. At a crossing of independently uniform thresholds in [-1/2,1/2], every clause violated on either side has all u_i at least 1/4. Each coherent entry from that clause contributes at least 1/256. This works even if many clauses contribute to the same entry: each term is counted once, and all signs agree.

For polygonal paths, the rounded walk almost surely has separate crossings. Every rounded vertex on the walk with a positive violation count is reached at some crossing. Thus M >= Bw/(256 n). The integral D against l1 arc length satisfies D >= Ww/(256 n), where Ww minimizes the sum over steps of the weights of clauses violated at either endpoint of that step. Indeed the expected sum of K at crossings of coordinate i is the integral of K times |ds_i| restricted to the threshold interval, at most the full integral of K times |ds_i|. Summing over i gives the claim. Repeated crossings are allowed. For absolutely continuous paths, polygonal interpolation converges uniformly and its derivatives converge in L1, so both costs converge.

The reverse comparison uses one straight segment per flip. A clause satisfied at both ends has a fixed true literal and vanishes in all mixed derivatives on the segment. Each of the three remaining entries has magnitude at most one. Thus M <= 6B/n and D <= 6W/n, with W defined by the same step union using ordinary counts. These inequalities are not exact continuous optima.

A sharper upper estimate follows without further sampling. For a clause violated at exactly one end, the other two literals must be false throughout the segment. If u is the moving literal's false factor, the sum of its three absolute mixed entries is 2u+u^2. This lies below the chord 3u. A clause violated at both ends contributes 3 throughout. Summing before taking the absolute value gives an upper bound valid even with cancellation. The peak along an interpolated walk is at most 3B/n. The integral is bounded above by (6I+8S/3)/n, where I sums the sizes of the intersections of the two failure sets and S sums the sizes of their symmetric differences over steps. The factor 8/3 is the integral of 2u+u^2 over 0<=u<=1 with l1 arc element 2 du. Both segment calculations are exact when pairs are unique.

## An explicit escape

For A and C9, use zero-based indices. The displayed 16-step path flips variables from true to false in this order:

    0  1  14  11  8  7  2  5  6  13  12  3  9  4  10  15

The 15 intermediate assignments have one violation each. In the clause order A0 through A15 followed by C9's rows 0 through 15, the failing indices are

    0  1  1  1  1  1  2  17  17  17  17  17  17  17  22

The path does not need to resolve every local failure immediately. It carries one failure while it changes several other coordinates. The full truth table proves that only the two constant corners satisfy the formula, so a zero-violation path is impossible. This proves B=1, including against paths that backtrack. All pairs are unique, so Bw=3.

The displayed path has I=10 and S=10. Its continuous interpolation has peak 3/16 and integrated cost 65/12, not just an estimate from the sampled corners. Neither is asserted to be the continuous infimum.

## Consequence beyond the registered panel

This is a deduction from the finite certificate, not a further numerical run. Take b copies of the A and C9 block. Between each successive pair X,Y insert the two clauses

    (X15 OR NOT Y0 OR NOT Y8)
    (NOT X0 OR Y1 OR Y9).

In each satisfying assignment every block is constant. The new clauses force consecutive blocks to agree, so the only solutions remain all true and all false. Every within-block pair used by the links has cyclic distance eight, absent from the original block. The two links use distinct pairs and no pair repeats anywhere. The formula has n=16b and m=34b-2.

Process blocks from first to last along the displayed path. Before a new block starts, the previous link's first clause is the only failure. The first flip of Y0 removes it. The next link cannot fail until Y15, the final flip. The reverse link is always satisfied: the preceding block is already false before the next begins to change. Thus there is never more than one failure. The two isolated solutions imply B>=1, so B=1 exactly for all b.

Consequently 3/(256n) <= M <= 6/n. Also 3(n-1)/(256n) <= D <= 12: every walk visits at least n-1 intermediate nonsolutions and the monotone witness has n steps with at most two distinct failures in each step union. Thus the peak goes to zero and the integral stays bounded, even though every variable differs and the satisfying set has only two points. The two endpoint support directions alone do not force a macroscopic barrier.

The sharper segment calculation gives M <= 3/n and D <= (b times 260/3 + (b-1) times 16/3)/(16b) = 23/4 - 1/(3b). Each intervening link contributes two one-sided violations and no common failure. These are explicit path upper bounds.

## What would force one?

The useful distinction is expansion of a projected set, not just rigidity of the Boolean solutions. Here is a second deduction using the same 16-variable blocks. Take a simple connected cubic graph on b vertices, put a block at each vertex, and number the three incident edges locally by ports 0,1,2. On an edge whose ports are p at X and q at Y, use

    (X_(p+3) OR NOT Y_q OR NOT Y_(q+8))
    (Y_(q+3) OR NOT X_p OR NOT X_(p+8)).

Again the links enforce equality of constant blocks. All pairs are unique: the three internal link pairs have distance eight, and on each edge the cross pairs in the two clauses are disjoint. There are n=16b variables, m=35b clauses and the same per-port occurrence counts for every such graph. The two solutions are unchanged.

Project to coordinate 0 of each block. For any Boolean assignment let S be the set where this coordinate is false. Let P count nonconstant blocks and Q count graph edges joining opposite constant blocks. Each nonconstant block violates an internal clause. Each edge counted by Q violates one link. Hence V >= P+Q. The graph cut of S has size at most 3P+Q, since an edge not counted by Q must touch a nonconstant block. Therefore V >= |boundary(S)|/3, with no restriction on the other fifteen coordinates.

If every set with b/3 <= |S| <= 2b/3 has at least c b boundary edges, the Boolean shell minimum is at least c b/3 throughout that interval. The preceding transfer gives M >= c/4096 and D >= (c/4096)(floor(2b/3)-ceil(b/3)+1). This is a linear integrated barrier. In contrast, for a circular ladder, process the two blocks of each column consecutively. At most six edge links can be active across the moving column and the two boundaries of the completed interval, and one block can be nonconstant. Thus B <= 7, M <= 42/n and D <= 84 by a length-n walk. The ladder and expanding graphs can have the same n, m, occurrence counts and two solutions. This is a geometric distinction, not a complexity separation. Both families have immediately available solutions. No claim about uniform random 3-SAT follows.

## Reproduction

Registration: 261b211837a22212e47f15f5f19ad040048345f6. Python 3.12.10 and NumPy 2.4.0. Run `python -B run.py replay.json` with a new output path, then `python -B verify.py replay.json`. The registered evidence is evidence.json, SHA256 06656c797430fb32bb53a20d8bc0e88b20f99ead5bd3753e095f1efdf91230c2 (LF bytes).

The generator enumerates false subcubes and computes full connectivity at successive integer levels. The independent verifier evaluates literal truth on all vertices and verifies 51 certificates. Each positive certificate provides both a path at the claimed level and a bit-packed cut closed under every permissible flip one level below. The first verification stopped on the mixed-sign control because its six clauses were listed in a different order in the independent reconstruction. Sorting only that expected list corrected the verifier. The original evidence and generator did not change. No spectra, fresh panel or cloud service were used.
