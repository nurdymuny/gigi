# When navigation agrees with the wrong position

December 20, 2026. Registered pilot completed. I asked whether the passive ICARUS advisory could tell me when a navigation estimate was no longer good enough to use. The simulator was ArduCopter itself, not the rigid-body model I originally used to develop ICARUS. I added GIGI as a second, distribution-based check. The important part of the experiment is that neither check was allowed to see the simulated aircraft's true position.

**Result in plain words.** Slowing the position reporting stream made a healthy autopilot look sufficiently reassuring to the ICARUS budget without the sampling check, even though its last reported position was already metres behind the aircraft. The sampling check prevented those calls, at the price of abstaining on the whole slow stream. A conventional age cutoff performed better on the clean slow stream. The more serious finding came when the GPS had a constant error: the estimator eventually came to agree with the erroneous GPS. GIGI delayed acceptance of that agreement, but only briefly. A conventional RMS diagnostic did exactly as well. I do not have a reliable navigation-confidence rule or a demonstrated advantage over that comparator yet.

## 1. The experiment

The [registration](REGISTRATION.md) was pushed at `3f77c10e` before starting any simulation. Its amendments (`1e2c63a6`, `ee527c20`, `93c8e476`) address input-hash transcription, WSL parent-process lifetime and genuine estimator preflight readiness. There were no threshold changes. The three completed guided flights were nominal, first-GPS loss, and a first-GPS latitude bias of `0.00013489824` degrees (15 m in the declared tangent ruler). Both fault commands were acknowledged at elapsed 5 s on the simulated clock. Takeoff was commanded to 15 m; the forward leg began at about 14.1 m, as the collector's threshold was 14 m. Northward velocity requests were 4 m/s for 25 s. The aircraft remained under the normal autopilot. After GPS loss, ArduPilot itself switched from GUIDED to LAND and reported an EKF failsafe. The biased receiver retained fix, and ArduPilot logged `GPS Glitch or Compass error` and a primary EKF lane switch. It remained in GUIDED. These responses are not attributable to ICARUS or GIGI.

For each flight I replayed two reporting paths: the original POS messages and the same log with a one-delivery-per-second bottleneck. The latter affects only the consumer of the position report, not navigation inside ArduPilot. Both replays use the same underlying SIM trajectory; each has 115 scored points (5 Hz after a 2 s warmup). They are paired measurements, not six independent flights. All 690 points were matched. The largest SIM matching gap was 5.915 ms. The time shown for command events is the latest observed autopilot boot time; it does not certify instantaneous actuator response. The largest difference between my tangent-plane distance and an independent spherical haversine calculation was under 0.000001 m in these trials.

Let the latest delivered position be `p(t)`, the latest valid receiver reading `g(t)`, and its reported age be at most one second. I calculate the horizontal disagreement `d = |p-g|`, with latitude and longitude converted to metres in a common local frame. Let `a` be the age of the delivered POS source timestamp, and `f` be the actual count of deliveries in the last two seconds divided by two. No truth is involved. The true error for scoring is separately `e = |p-p_SIM(t)|`; I counted a sample as hazardous if `e > 2 m`. This is a study threshold, not an aviation safety criterion or an estimate of collision risk.

The pinned ICARUS functions use `f_max = 1 Hz` as a declared report-bandwidth requirement and `k = min(4,max(1,2/f))` when `f < 2 Hz` (the code guards division by zero), otherwise `k=1`. I supply an assumed envelope of 2 m/s^2 for four seconds and zero jerk, giving the uninflated scalar radius 16 m. The inflated radius is `r=16k`, the existing budget uses `e_geom=.05rk`, `e_link=d`, `xi=4a`, `delta_indep=.01(e_geom+d)` and `zeta=.5r(k-1)`. Its total is the square root of the sum of the four squared error terms, plus `zeta`. The original ICARUS classifier returns Observe on a limited sampling check, otherwise it returns Confident at or below `0.2r`. The ablation sets `k=1` and removes only the sampling verdict for the same observations. Missing GPS or position prevents both calls. These numbers are model allowances, not a validated reachable set or a probability.

For GIGI I measured the 1D two-Wasserstein distance between the most recent two seconds of causal GPS disagreement and the single 15-point nominal-native calibration segment (elapsed 2 to 5 s). In empirical quantile notation, `W2^2 = integral_0^1 (F_recent^-1(u)-F_ref^-1(u))^2 du`. The native Rust routine integrates the two step quantiles exactly as a finite sum, subject to floating-point arithmetic. I abstain if `W2 > 1 m` or if the diagnostic is unavailable. The companion control uses `|RMS_recent - RMS_ref| > 1 m` on precisely the same input. Neither distance is a probability of correct navigation. The conventional comparator checks valid/fresh first GPS, POS age at most 0.4 s and the primary EKF's XKF4.SP squared position innovation test ratio at most 1 (age at most 1 s). I also retain its GPS/age-only version. These are explicitly defined comparators, not the whole ArduPilot failsafe system.

## 2. Results

The table entries are **Confident calls / hazardous Confident calls**. Every row contains 115 matched scoring points. `H` counts all true errors above 2 m, whether or not any rule called Confident.

| Flight / report stream | H | GPS + age | + EKF SP | ICARUS no sampling | ICARUS | + GIGI W2 | + RMS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nominal / native | 0 | 115 / 0 | 115 / 0 | 115 / 0 | 115 / 0 | 115 / 0 | 115 / 0 |
| Nominal / 1 Hz | 46 | 46 / 0 | 46 / 0 | 89 / 20 | 0 / 0 | 0 / 0 | 0 / 0 |
| GPS loss / native | 62 | 17 / 0 | 17 / 0 | 17 / 0 | 17 / 0 | 17 / 0 | 17 / 0 |
| GPS loss / 1 Hz | 87 | 8 / 0 | 8 / 0 | 13 / 2 | 0 / 0 | 0 / 0 | 0 / 0 |
| GPS bias / native | 49 | 115 / 49 | 66 / 49 | 66 / 49 | 66 / 49 | 57 / 40 | 57 / 40 |
| GPS bias / 1 Hz | 73 | 46 / 18 | 27 / 18 | 48 / 37 | 0 / 0 | 0 / 0 | 0 / 0 |

| Flight / report stream | Median error (m) | 95th sample percentile (m) | Max error (m) | Errors >1 / >2 / >3 m |
| --- | ---: | ---: | ---: | ---: |
| Nominal / native | 0.278 | 0.300 | 0.300 | 0 / 0 / 0 |
| Nominal / 1 Hz | 1.879 | 3.503 | 3.558 | 91 / 46 / 23 |
| GPS loss / native | 6.070 | 19.361 | 19.740 | 64 / 62 / 61 |
| GPS loss / 1 Hz | 6.070 | 19.361 | 19.740 | 103 / 87 / 74 |
| GPS bias / native | 0.300 | 14.756 | 14.767 | 49 / 49 / 49 |
| GPS bias / 1 Hz | 3.403 | 14.722 | 14.756 | 100 / 73 / 59 |

The sampling predicate was active on every point of each 1 Hz replay, and none in the nominal or biased native streams. It also activated on 55 native points in the GPS-loss episode, where the original POS reports ceased arriving normally. With the sampling check removed, 59 hazardous Confident calls occurred across the three slow-report replays. With the check enabled there were zero, but also zero Confident calls of any kind. This is the expected behaviour of a refusal at a fixed sampling requirement, not evidence that the rule has learned the aircraft's motion. In the nominal slow-report replay the simple 0.4 s age rule made 46 safe calls: useful coverage that the sampling rule forfeited.

The native GPS-loss replay abstained first at elapsed 5.4 s, 7.2 s before the first registered true error over 2 m at 12.6 s. The conventional comparator made the same calls. There were 98 samples without a usable GPS reading. Because the autopilot changed to LAND and its estimate/reporting behaviour changed, this is not a comparison at identical physical trajectories between the loss and nominal flights.

## 3. The result I would not want to miss

The GPS bias native replay initially abstained at elapsed 5.4 s. At 15.2 s the `POS` report jumped into a region of approximately 14.4 m true error. The position disagreement with GPS was only 0.712 m, POS source age 0.0344 s, delivery rate 25 Hz, and the logged EKF SP was 0. The existing ICARUS budget and conventional comparator both called Confident. GIGI still saw a large residual distribution shift (`W2=12.465 m`), so it abstained. This was a genuine difference on the same observations, but only a temporary one.

At elapsed 17.2 s, the true horizontal error was 14.756 m. The GPS disagreement was 0.979 m, POS age 0.0344 s, `SP=0`, `W2=0.126 m` and the RMS shift was 0.013 m. All of the native confidence checks accepted the report. The estimator's agreement with the biased sensor looked like the calm part of the flight again.

GIGI removed exactly nine hazardous Confident calls from ICARUS's 49 in this native-bias episode without removing any of its 17 healthy Confident calls. The RMS control removed the **same nine individual calls**; the two combined rules made identical binary decisions across all 690 points. GIGI's remaining 40 hazardous calls are not close misses of the 2 m threshold: they also exceed 3 m. The full combined rule therefore still failed decisively in a case with valid, frequent navigation reports. I would not use the agreement of either diagnostic as evidence that the position was trustworthy.

The mathematical reason is not peculiar to a Wasserstein metric. For an additive common displacement `b`, the residual is invariant under `(p,g) -> (p+b,g+b)`. Any decision made only from the residual and unchanged reporting times sees exactly the same inputs. An anomaly test on those residuals may catch the transition while the two positions disagree, but cannot guarantee detection after both have shifted together. This illustrates a limitation of identifiability, not a new theorem about optimal transport or the ArduPilot EKF. An independent geometric observation, sensor constraint, or state-dependent error bound would be required to distinguish such cases. The actual simulation gives one example of the problem and does not prove the shift mechanism for every estimator.

## 4. Predictions and validation

- P1 met: native healthy stream and artificial slow stream separated by the declared sampling threshold. The exact native Rust fixture also exercised both branches and the ablation.
- P2 met on all three slow-report replays: 20, 2 and 37 hazardous calls became zero. Coverage fell to zero. The conventional age control was stronger than blanket abstention in the nominal replay.
- P3 met: on the nominal native stream, ICARUS called Confident on 115/115, with zero scores over 2 m. This is not a statistical safety confidence bound.
- P4 exploratory: GIGI improved over the ICARUS budget in the native-bias episode; the simple RMS test tied exactly, and neither resolved the persistent biased estimate. No distinctive GIGI advantage is established. The original autopilot also produced warnings and changed EKF lanes, so this is not a claim that the experimental diagnostic detected a fault no existing autopilot logic detected.
- P5: all three original flight intervals completed, fault parameter values were acknowledged, and all scoring points had actual truth matches. The scored net horizontal displacement was about 91.27 m nominal, 60.02 m GPS loss, and 90.87 m GPS bias. The pinned Rust source modules plus adapter passed 31 tests. The four replay fixtures passed, including the planted 3.2 m stale-position example, GPS missingness, W2 shift and truth mutation. Independent scalar rules reproduced each CSV field and aggregate count on all 690 rows. Replaying the three compressed observation exports through the native adapter reproduced all ten generated output files byte for byte (three exports, six CSVs, results JSON).

The preliminary failed attempts were kept, not silently replaced: a transcribed hash stopped before launching; a Windows-to-WSL path quoting error stopped before launching; two starts exited without a heartbeat; a shell expansion error prevented the corrected parent launcher from starting normally; and one genuine preflight run refused the arming request (`Need Position Estimate`). The final preflight waited for the autopilot's native absolute horizontal position validity, then armed without forcing. Its earlier refusal's log hash is archived. No partial flight was used for scoring. There were exactly three completed flights, no reruns to improve the outcomes, and no hardware or cloud spending.

## 5. Next question

This is a three-episode computational pilot. It does not estimate the distribution of flight failures, provide an attitude covariance calibration test, or validate an airworthiness decision. The experiments concern horizontal position under one model, one commanded flight and two simulated receiver faults. They do not test vehicle IMU aliasing, GPS spoofing against physical hardware, independent sensor fusion, adaptive navigation, or whether ICARUS can control a vehicle. The two replay arms share the same flights and the points within a flight are serially dependent; their counts cannot be treated as independent trials.

For the next registration I would focus on the ambiguity exposed here: can a properly time-aligned independent observation of displacement (for example a separately simulated visual or inertial reference, with declared error model) break the common-mode agreement? I would make it compete against a conventional innovation-plus-freshness test and require nonzero safe coverage and low hazardous coverage together. I would also test a fault that corrupts the two references together, to ensure the confidence rule abstains when independence is unknowable. I have not run those tests. The first experiment has already falsified the stronger intuition that reliable timing plus local agreement can be enough on their own.

Evidence: [scored results](evidence/RESULTS.json), [nominal](evidence/nominal-receipt.json), [GPS loss](evidence/gps_loss-receipt.json), [GPS bias](evidence/gps_bias-receipt.json), [validation](evidence/verification.txt), [replay procedure](README.md).
