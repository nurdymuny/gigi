# What a second ruler can tell me about a wrong position

December 20, 2026. Registered independent-range study. In the [first SITL study](../RESULTS.md) the GPS and estimator had agreed on a position almost 15 m from the simulated aircraft. I wanted to know whether I could reject that agreement without losing the position estimates I could use. I gave a separate measurement model a fixed geometric reference: four virtual range anchors. Then I asked it a slightly different question from ordinary multilateration. Is *every* position consistent with my measurement enclosure close enough to the reported position, or is *no* such position close enough?

**Result in plain words.** In the three fresh flights with honest independent ranges, the certificate accepted all 247 healthy horizontal position reports and rejected all 98 reports farther than 2 m from the aircraft. The previous combined ICARUS/GIGI advisory would have accepted 80 of those 98 wrong reports. The new gate removed all 80 and preserved every one of the previous advisory's 149 healthy calls. An ordinary squared-range least-squares point estimator, given the same ranges, made the same binary calls. I have earned a conditional geometric guarantee, not evidence that my method beats ordinary multilateration on these flights. The biggest qualification is what happens when the second ruler shares the first one's error.

## 1. What I actually measured

The [registration](REGISTRATION.md) was committed and pushed as `85b6894f` before collection. Three fresh ArduCopter 4.5.0 SITL episodes completed, without restart, unsafe arming override, or threshold changes. I kept the original takeoff, northward mission, parameters and conventional health comparator. One was nominal. In the other two I applied a +15 m latitude offset or a -12 m east-coordinate offset (westward) to the *first simulated GPS receiver* at commanded elapsed 5 s. Acknowledgments and each log hash are in the receipts. Both fault episodes logged a GPS glitch/compass warning and an EKF lane switch; both ended in GUIDED. The simulations were local and the advisory never commanded the vehicle.

The new reference is a deliberately simple *virtual horizontal range model*, not an actual second GPS, UWB radio, camera or SLAM sensor in ArduPilot. Its anchors, in the local tangent frame (north/east, metres), are `(-20,-30)`, `(120,-30)`, `(-20,30)` and `(120,30)`. They are known in an independent world frame. At each of the original 5 Hz evaluation grid points I acquired a synthetic measurement at the latest causal SIM timestamp, maximum grid lag 34.911 ms, then evaluated the navigation estimate available at that timestamp. Thus the model has exact acquisition-time alignment and zero added reporting latency; the lag is relative to the grid, not a mismatch between the truth and range epochs. I used the actual unrounded SIM and delivered POS coordinates in the same tangent ruler for scoring. All 345 primary scoring points were matched, with no invalid points. The six reported arms contain 690 matched scores because three are additional replays of the north-bias flight, not extra flights.

I generated the ranges using integer millimetre simulator positions, exact integer square roots rounded to centimetres, and independent pseudorandom integer noise from -8 to +8 cm using the registered seeds. The declared +/-10 cm allowance covers rounding plus noise. A separate squared-integer check confirmed the actual generator point was inside every available range interval. This construction uses SIM truth to *generate* a sensor observation just as a simulation model must, but did not supply the coordinates to the decision. I keep the observation and truth ledgers separate. The native range witness receives only reported position in centimetres, four ranges, declaration of reference independence and age. The existing ICARUS/GIGI adapter sees only navigation diagnostics. Neither receives the simulated position or fault label. The error allowance and anchor positions are inputs to the model, not measured properties of real hardware. The native numerical API checks a 1 km integer coordinate/range domain, far outside this experiment's recorded trajectory.

## 2. What the geometry proves

Let z=(x,y) denote the unknown position in centimetres. For known anchor a_i, measured range r_i and allowance B=10 cm define

`L_i = max(0,r_i-B)^2`, `U_i = (r_i+B)^2`.

If the observation is valid under the declared model then `L_i <= |z-a_i|^2 <= U_i`. For two anchors of the form (A,C) and (D,C), A<D, subtract the squared distances:

`|z-(A,C)|^2 - |z-(D,C)|^2 = 2(D-A)x + A^2 - D^2`.

The y dependence has disappeared and I have an interval for x. The lower endpoint is `(L_left-U_right+D^2-A^2)/(2(D-A))`; the upper is `(U_left-L_right+D^2-A^2)/(2(D-A))`. Intersect the two such intervals from the two horizontal pairs, and repeat with the vertical pairs. I compute their numerators using integers, check exact intersection before rounding, then round lower endpoints downward and upper endpoints upward. Every point satisfying all four original range inequalities lies in the resulting closed rectangle. The rectangle is only an outer enclosure: nonemptiness does not establish that the original annuli intersect, and inconsistency that the interval intersection cannot detect need not be revealed by this check.

Now let p_c be the reported position rounded to centimetres. The least squared distance to the rectangle is obtained by clamping each coordinate of p_c to its interval. The greatest is the maximum over the four rectangle corners. Both squared distances are exact integers in this implementation. The simulator model rounds truth to millimetres and the request rounds the position to centimetres; the combined change in their Euclidean separation is at most `sqrt(2)*(0.05+0.5)` cm, strictly under 1 cm. If the upper squared distance is at most `199^2`, the actual model error is strictly below 2 m. If the lower squared distance exceeds `201^2`, it is strictly above 2 m. All other results are inconclusive or refused. Missing or stale measurements and nondeclared independence refuse. The study checks neither reference integrity nor an airworthiness margin; the geometric statement presupposes valid, bounded, correctly aligned ranges from the declared frame.

For the comparator I also solve ordinary unweighted centered squared-range least squares, eliminating the constant term in the equations `(|a_i|^2-r_i^2)/2 = a_i dot z - |z|^2/2`. The centered anchor design is orthogonal, so the x and y point estimates are averages of the two corresponding pair estimates. I call if that point is within 200 cm of p_c, using the same availability/provenance checks. The point test does not certify the whole bounded set and can still report a point when the rectangular enclosure is empty. Both methods are basic established Euclidean ranging calculations; I claim no novelty for trilateration, interval arithmetic, or least squares.

## 3. The primary results

The prior column is the actual previous ICARUS classifier together with the native GIGI Wasserstein diagnostic, calibrated once from the new nominal flight's 2-5 s GPS disagreement. For the separate GPS-age/EKF-SP comparator I use the same prior pilot thresholds. Each table pair is **accepted / accepted despite true error >2 m**. The certificate alone concerns horizontal position, not all the conditions of the original broader advisory; the gate column retains those conditions by requiring both the certificate and the prior call.

| Fresh flight | Healthy / hazardous | GPS-age/EKF-SP | Prior | LS point | Certificate alone | Prior AND certificate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Nominal | 115 / 0 | 115 / 0 | 115 / 0 | 115 / 0 | 115 / 0 | 115 / 0 |
| +15 m north GPS | 66 / 49 | 66 / 49 | 57 / 40 | 66 / 0 | 66 / 0 | 17 / 0 |
| -12 m east GPS | 66 / 49 | 66 / 49 | 57 / 40 | 66 / 0 | 66 / 0 | 17 / 0 |
| Total | **247 / 98** | 247 / 98 | 229 / 80 | 247 / 0 | **247 / 0** | **149 / 0** |

The standalone certificate's verdicts were 247 within, 98 outside, zero inconclusive, zero refused across these honest primary arms. The prior gate lost none of the prior's healthy calls: 115/115, 17/17 and 17/17. I do not interpret the additional 98 healthy positions accepted by the standalone geometric rule as authorization to fly when other ICARUS checks refuse. As a separate position assessment, it has information the prior budget did not have. With the conservative conjunction it has removed the 80 bad calls without increasing healthy abstentions compared with that budget.

| Fresh flight | Median error (m) | 95th sample percentile (m) | Max error (m) |
| --- | ---: | ---: | ---: |
| Nominal | 0.122 | 0.145 | 0.156 |
| +15 m north GPS | 0.135 | 14.911 | 14.922 |
| -12 m east GPS | 0.135 | 12.007 | 12.012 |

The error threshold is from registration, not selected from these observed clusters. The first error over 2 m was at grid elapsed 15.2 s in both biased flights, around ten seconds after the bias was introduced. These are repeated time observations on three simulator episodes, not three hundred and forty-five independent trials.

### A concrete witness

At grid elapsed 17.2 s in the north-bias episode, the actual sampled time was 69.599649 s on the boot clock. The reported position was approximately (78.7371, 0.0091) m and the true position was (63.8259, 0.0091) m, for a 14.9112 m error. GPS and the estimator disagreed by only 0.9785 m, the EKF SP was zero, and GIGI's prior Wasserstein score was 0.0281 m. The old rule had called Confident. My four new range measurements were 8906, 6364, 8910 and 6376 cm. The exact rectangle was `[6375,6395] x [-34,9]` cm. The lower and upper squared distances from the rounded reported position were 2187441 and 2248226 cm^2. Even allowing for all declared observation uncertainty and the rounding reserve, every candidate position in this rectangle was far outside the 2 m acceptance ball. I did not need to see the SIM position to issue that verdict.

The ordinary LS rule refused the same report. Across all six arms, including the controls below, its binary decisions and those of the certificate alone were identical on all 690 scored points. The conjunctions therefore tied as well. On these data the point method was sufficient for the classification; the stronger result is the conditional logical meaning of the interval witness, not a higher empirical score.

## 4. The second ruler must be independent

I replayed the north-bias flight with three prespecified changes to the range model only. All have the same 49 hazardous and 66 healthy positions. At grid elapsed 10-15 s I removed the ranges entirely in the missing-reference arm. The two shared-reference arms instead translate the synthetic range generator by +15 m north from elapsed 5 s onward, using identical noise and ranges in both. In one I disclosed the lack of independence; in the other I deliberately supplied a false declaration that the second reference was independent.

| Reference model | Within / outside / inconclusive / refused | Certificate calls / hazardous calls | Prior AND certificate calls / hazardous calls |
| --- | ---: | ---: | ---: |
| Honest | 66 / 49 / 0 / 0 | 66 / 0 | 17 / 0 |
| Missing 5 s | 41 / 49 / 0 / 25 | 41 / 0 | 17 / 0 |
| Shared, disclosed | 15 / 0 / 0 / 100 | 15 / 0 | 15 / 0 |
| Shared, falsely declared independent | 64 / 51 / 0 / 0 | 64 / 49 | 55 / 40 |

The missing/reference-disclosed cases refused every affected point. The hidden case was the appropriate negative control: it violates the theorem's sensor assumptions, and the procedure was unable to discover the lie from the ranges alone. All 100 post-fault points in those two shared-reference arms had true physical positions outside the declared range envelopes. At the same 17.2 s example, the falsely declared reference enclosure moved to `[7874,7897] x [-28,7]` cm. Its maximum squared distance from the reported position was only 1370 cm^2, less than the 199^2 threshold. The certificate called within although the true error was 14.9112 m. It confirmed closeness to the wrong world frame.

This is useful because it exposes exactly which condition does the work: the placement of the independent world reference and the validity of its signed error allowance. Geometry removes a common GPS error only when that geometry is not also displaced. A synthetic generator that supplies that assumption cannot validate it for real sensors. Nor can a metadata bit, witness, or apparent agreement supply proof of reference provenance by itself.

## 5. Registered gates and verification

- G1 passed. Both native adapters ran. The historical bridge used the same pinned ICARUS envelope and GIGI W2 source modules as the first pilot. The new research adapter compiled and passed five Rust tests including exact signed rounding, empty intersection, stale/missing ranges, displaced candidate, untrusted reference, boundary inconclusive and strict input schema. Five additional Python fixtures passed, including causal time alignment and the two identical-range shared-reference cases. The independent Fraction reference re-derived each rectangle by searching parallel anchor pairs, solved the centered normal equations separately, and computed maximum distance by enumerating corners. It matched all 750 native verdicts/rectangles/LS comparisons, including warmup and controls. Both generated measurement rounding and source containment were checked by squared integer inequalities. The physical model truth was in each honest primary envelope. Altering the separate scoring truth changed errors but did not change the observation inputs or any decision.
- G2 and G3 passed. On each primary arm the conjunction removed every prior hazardous call while retaining 100% of prior healthy calls. All healthy points passed standalone position certification, including the 115 nominal points. All 98 true errors above 2 m in the primary arms were certified outside. No numerical advantage over the LS point comparator was observed.
- G4 passed, including the intentionally adverse result: 49 wrong within certificates when the second measurement frame was secretly shifted. Refusing the disclosed condition prevented them.
- G5 passed. Three complete flight receipts, logs hashed, 15 gzipped scientific/observation/truth ledgers, six result CSVs and the summary are archived. The independent scalar replay matched all 690 scored rows and summary fields, with exact matches of the integer witnesses, canonicalized rational LS centers and documented tolerance for floating scalar values. Regenerating all 15 compressed ledgers from the archived scientific channels was byte-identical. A second native replay reproduced all seven scored output files byte for byte. No additional flight is needed to reproduce these results.

## 6. What remains

The first pilot gave me an example of confident disagreement with truth. This experiment gives me both a repair under a specified condition and a counterexample when I remove that condition. It does not validate a real ranging sensor, survey the anchors, estimate actual latency, model slant range and unknown altitude, or establish independent navigation integrity. It does not validate a controller or a real aircraft, and it makes no probabilistic claim based on independent samples. GIGI's original distribution diagnostic remains useful as part of the prior comparison but did not reveal the persistent common error. The interval witness is a study-specific adapter and not a production GIGI operation. A later implementation would have to establish and track reference identity, frame transformations, bounded sensor and clock error, missingness and common-source dependencies. I would test geometry degradation, asynchronous observations and shared-frame errors before considering a field trial or claiming a distinctive GIGI performance advantage. Those tests have not been run.

All flights and replays were local. There was no hardware purchase or cloud spending. See [scientific evidence](evidence/RESULTS.json), [registration](REGISTRATION.md), [validation](evidence/verification.txt) and [reproduction guide](README.md).
