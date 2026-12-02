# COMPARE_PATHS v1: the route, the clock, and the evidence

Status: proposed acceptance contract. No production rollout is implied.

## Contract

```sql
COMPARE_PATHS stroke_a TO stroke_b ON (rhx, rhy, rhz) ALONG timestamp
  CHART c3_camera UNIT source_coordinate CLOCK_UNIT source_tick
  TOLERANCE 2 MAX_GAP 100;
```

One bundle per trace; compare every visible record, not a favorable subset. Same
2..16 distinct numeric coordinate names on both sides and a separate numeric clock;
2..512 records per side. Select the complete observed state with `ON`, or explicitly
declare a different chart when projecting it. Caller-supplied chart and units are
assertions, not inferred facts; reject any contradictory units declared in the
schema. Euclidean distance in that chart, without per-bundle rescaling, fitted frame
registration, phase shifts, address-based pairing, or reversal. Coordinates and clocks
must be finite and have absolute value <= 1e100; integer values must convert exactly.
Reject requested fields with defaults, encryption, or nonidentity gauge transforms.

Snapshot both bundles under the same engine read guard. Sort each trace by its clock
before comparison. Refuse duplicate clocks and any gap above the positive `MAX_GAP`;
never interpolate across a refused gap or silently skip a row. The gap check does not
certify a hardware clock or time synchronization. Clock values set order, not the shape
distance; clocks need not share an origin. Report elapsed times and both durations
separately, not a synchronization, causal, or physical speed inference.

The first row is a `summary`: input identity, chart/unit declarations, ordered field
names, row counts, tolerance, clock gap cap, observed maximum gaps, durations, discrete
and polygonal intervals, maximum geometric edge upper bound, and a `bottleneck_step`
index into the remaining `match` rows. Each `match` row returns zero-based sorted
sample indices, original clock values, elapsed values, original coordinate vectors,
and the distance interval. The clock is unique within a trace, so bundle name and
clock recover the source row. The witness explains an achievable upper bound; it is
not claimed to be the unique optimal continuous alignment. No writes or public GQL
allowlisting. Refusals carry actionable errors, never a success-only envelope.

## Mathematics and numerical contract

For point sequences P and Q, let d(i,j) be Euclidean distance. A discrete coupling
starts at (0,0), ends at the last pair, and steps in (1,0), (0,1), or (1,1). Its cost
is the largest d along it. The minimax cost D follows the exact real recurrence

```text
F(i,j) = max(d(i,j), min(F(i-1,j-1), F(i-1,j), F(i,j-1)))
F(0,0) = d(0,0); out-of-range predecessors cost +infinity.
```

Induction on i+j proves optimality: a coupling to a cell enters from one of these
three predecessors and pays at least the current distance. Backtrack the minimizing
upper-cost predecessors; prefer diagonal, advancing left, advancing right on ties.
Work is O(m*n*d), storage O(m*n), witness length at most m+n-1.

Distance enclosures apply to binary64 coordinates actually stored. Use outward
rounding for subtraction magnitude, nonnegative squaring/summation, and square
root, preserving known exact zero. Because min and max are monotone, running the
recurrence on the two endpoints encloses D. In particular there is no epsilon-based
admission just above tolerance. Check rounded clock differences against the cap
using the sign of their error-free subtraction residual at equality.

Let D_c be continuous Frechet distance for the line segments between the observed
vertices (not the unobserved physical trajectories). Let L be the longest segment
of either polyline and E be the larger endpoint separation. Then

```text
max(0, E, D - L) <= D_c <= D
```

The upper bound follows by affine interpolation along a discrete coupling and the
convexity of the Euclidean norm. For the lower bound, follow any continuous monotone
coupling, advancing the vertex pair whenever either trace reaches its next vertex.
One trace is then at a vertex, and the other differs from its last recorded vertex by
at most L; simultaneous advances are allowed. Take the infimum over couplings.
The endpoints also have to be matched. See [Eiter and Mannila, lemmas 2 and 3](https://www.kr.tuwien.ac.at/staff/eiter/et-archive/files/cdtr9464.pdf).

Use the lower endpoints of D and E and upper endpoint of L, rounding the
subtraction down. Verdicts: `within_tolerance` for upper <= tolerance; `different`
for lower > tolerance; `unresolved` otherwise. Coarse resampling can widen the
bracket rather than produce a false result. Clock reparameterization at fixed
vertices leaves the shape answer unchanged; changing the sampling can change the
discrete value. No claim about unsampled motion, statistics, or sensor calibration.

## Fixed gates before push

| Gate | Required outcome |
| --- | --- |
| CP01 | Behavioral RED on a compiling stub. Exhaustively compare tiny grids against an independent enumeration of monotone traversals; verify interval containment, witness links and the reported bottleneck. |
| CP02 | Timing changes alone preserve geometry; interior detour and reversed traversal are distinguishable; identical straight polylines sampled differently never turn into a certified mismatch. Adjacent binary64 tolerances may produce `unresolved`, not a false decision. |
| CP03 | Refuse missing measurements, incompatible units, duplicate clock, over-cap traces, and excessive clock gap; equality at an exactly represented gap cap is allowed. No proof on a truncated record set. |
| CP04 | Native engine and HTTP GQL return real summary/witness rows, not a success envelope. Also test the mmap view and explicit refusal. |
| CP05 | Deliberate removals of clock ordering, ordered coupling, longest-edge correction and clock-gap refusal must be detected. |
| CP06 | Run the pinned real-data gate below on a freshly linked isolated server. Independently recompute via threshold reachability (not the engine's optimization recurrence), verify all witness records and their distances, and retain request/response receipts. |
| CP07 | Run the repo's full default Rust suite and the focused production-feature surface checks; bind the final worked-case receipt to the exact binary and pushed source. No deployment. |

## Frozen public worked case

Madeo, Wagner, and Peres, [Gesture Phase Segmentation](https://doi.org/10.24432/C5Z32C),
UCI Machine Learning Repository, CC BY 4.0. Fetch the [original archive](https://archive.ics.uci.edu/static/public/302/gesture+phase+segmentation.zip),
SHA-256 `58e7259cf700fa5001ade8983bea853508c529ede030e97e76decb9952352693`.
Use original `rhx`, `rhy`, `rhz` and integer `timestamp` columns from `c3_raw.csv` in
its own camera chart. Use repository source units (no inferred metres or seconds),
zero-based data row ranges `[begin,end)`, contiguous rows, no coordinate modification,
no alignment fit and no time normalization. The annotated strokes were selected in an
independent source survey to demonstrate the comparison, not as held-out classification
data. `TOLERANCE 2` is an illustrative comparison budget, not a calibrated error bar.

- Close route despite unequal recorded durations: `[234,284)` vs `[890,904)`, XYZ,
  within tolerance. Require exact stored durations 1632 and 433 source ticks.
- Projection pitfall: `[641,672)` vs `[890,904)`. Both 3D endpoint distances are
  below tolerance, but XYZ is `different` and XZ is `within_tolerance`. Require a
  full-dimensional lower bound above 3 and an XZ upper bound below 1.7.
- Actual missing interval: `[469,474)` contains the 40036-tick jump in the archive.
  At `MAX_GAP 100`, refuse this input, not a fabricated straight bridge.

The reproduction program must retain both traces' source row ranges, the full matched
clock pairs, and per-case oracle results. Data are fetched from source, not vendored.
