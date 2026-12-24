# Flat faces: finite checks and exact connectivity

The [mathematics](PROOF.md) precedes the checks. I will verify its constants with rational bounds, then test the geometry on fixed inputs. No spectral analysis, no cloud, no new random draws. The target is not a proof of the probability theorem by sampling.

## Arithmetic gate

Use the rational exponential and logarithm enclosures from ../component_bounds.py to check the exponents, finite dimension and probability statements in §4, including the conditioning factor. Stop on a failed inequality.

## Small exact panel

Use the six mixed clauses on three variables, the single positive triple on three variables, joint9 from ../joint-support/run.py and all twelve archived n=12 cases (631700 through 631711) from the same source. Use k=0,1,2, except joint9 at 0,1 only. Include empty sublevels. Enumerate the full Boolean cube and independently generate all maximal admissible partial assignments by freeing coordinates in covers of low corners. Compare **entire component partitions**, not counts, using edges with at most one conflict. Report the graph with intersection-only edges separately. Predict joint9 disconnected at zero and joined at one, and the mixed triple disconnected at zero and joined at one. At k=0 intersection alone suffices. A planted negative control is the mixed triple at k=1: the only edges guaranteeing five clauses have a constant endpoint. The two stars are disjoint, so intersection alone must fail.

For every low corner and every edge with both ends low, compute the largest clausewise face of §5 by exact branching on forbidden sets. Check the dimension by independent exhaustive subsets on n<=12 and by direct verification of the optimization recursion on joint9. Count occurring coordinates only. Verify the entire parallel endpoint failure sets and the clausewise requirements. Report zero dimensions too. This small panel tests the deterministic statements, not the large-n bound.

## Larger archived cases

Replay the formula and two endpoints from ../../../research/sat-escape-or-margin-20261224/scripts/barrier.c, random 4.2 at n=1000 and 2000, seeds 1 and 2 each. Use the original unsigned xorshift64, clause order, starting bits and probSAT rule with up to 2,000,000 flips per endpoint. Check the endpoint Hamming distances against the four g_r42 logs. Retain any cap, no replacement. The original pseudorandom generator uses modulo reduction; these are diagnostics, not exact independent draws from the proof law.

For each recovered solution and each incident satisfying edge, construct additional directions by scanning eligible occurring variables in increasing order and taking each if no selected variable shares a clause. Check the clausewise conditions independently. Report minimum, median and maximum dimensions; contrast with the number of individually free moves. These are lower witnesses, not maxima or an exhaustive claim for those formulas. No connectivity extrapolation.

## Independent evaluation

For each small face and each larger solution or edge face, compare normalized E, all mixed entries and free Hessian columns at the original point and at a simultaneous interior displacement (free spins 0; pivot 0 for edges). Use exact integer arithmetic with denominator 64. In the small panel also compare failure sets at every parallel corner. Include a mutation that frees all three variables of the positive triple from the all-true solution: the checker must detect failure at the all-false corner and nonconstant energy. Stop on a mismatch; report scope, counts, exceptions, receipts and source.
