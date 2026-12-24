# Same answers, same index, different work

**Decision: no support under the registered rule.** Registration 61bd8155; the original attempt stopped at the inspection cap before scores. Amendment c3a189e8 changed only the ternary control and retained the original panel. The binary result is unchanged in design. All runs were local CPU. No further panel was drawn.

There were 72 families of 12 rewrites. The first 24 families fitted the models. In the remaining 48, every family had variation in the interior negative index and in work. In every family at least two formulas tied on that index but differed in work. This happened under both first guesses and in both widths. A tie does not rule out a statistical association, so the predictive test matters.

| Width and first guess | Interior index | Origin index | Cheap features | Cheap + interior | Increment |
|---|---:|---:|---:|---:|---:|
| Binary, false | -0.010074 | -0.005566 | -0.002764 | -0.013906 | -0.011142 |
| Binary, true | 0.003291 | -0.004266 | -0.007248 | -0.003989 | 0.003259 |
| Lifted, false | -0.017701 | -0.005448 | -0.002599 | -0.021934 | -0.019335 |
| Lifted, true | 0.001987 | -0.004266 | -0.007248 | -0.005598 | 0.001651 |

Values are held-out centered R-squared, except the increment, which is the difference in two such scores. Zero predicts no deviation from the family mean. Negative scores have greater squared error than that baseline. The binary false-first bootstrap intervals are [-0.029428, 0.007995] for the index and [-0.031363, 0.008065] for the increment. Neither lower endpoint is positive. The intervals resample evaluation families with the fitted model held fixed. This is a contrast, not an absolute time forecast.

## A specific pair

Family 71, variants 0 and 2 (zero based), both have seven negative eigenvalues out of 48 at the shared interior point. False-first DPLL performs 6,490 versus 13,192 literal inspections, with 3 versus 15 attempted branches and 1 versus 6 conflicts. The second takes more than twice the inspection work. These are the largest differing inspection counts among tied interior indices in that held-out comparison, chosen after scoring to illustrate the result. The two formulas are in completed/panel.json. Both have the same unique satisfying assignment. Both cost 480 arc inspections in the two full implication-graph traversals, just like every binary formula in the panel. That latter count excludes graph construction and is not a speed comparison.

## What the controls tell us

The squared off-diagonal norm at zero is constant within each family. A redundant pair occurs once and contributes a mixed entry of +4 or -4, hence the same squared entry. All repeated pairs are in the unchanged base. In the lift the mixed entries involving variable 49 cancel, while the original mixed entries double. Thus the two-feature baseline effectively has only one varying feature, the positive literal fraction. This is a weak baseline, not a comparison against a strong solver predictor.

The lifted cases are not independent replications. With 49 set first, one clause in each pair is satisfied and one recovers the original binary constraint. The search follows the binary tree with one extra initial choice. Each binary clause inspection costs six literals in the lift, except that a unit or conflict ending a scan in the first copy saves three. The initial scan costs 720. The independent counter checks this relation on every case. These results do not test generic random 3-SAT.

## Reproduction and evidence

Use Python 3.12.10, NumPy 2.4.0 and Z3 5.3.1. From this directory run `python -B study.py replay` with a new output directory, then `python -B verify.py replay`. The original failed code is first_attempt.py. The amended driver verifies the frozen evidence/panel.json hash, checks the generator against those exact cases and uses the original DPLL after relabeling in the lift only. The actual completed files are under completed/. JSON hashes use LF line endings.

- Panel: 0b71d0402f38bfd719690507ee728c28940fa5d8c5771cf123e230136f34e18e
- Rows: 446b30eb00337df6535961df63c4c819b6f5e4585f8573e3baed61575692413d
- Scores: 965353c83a98469c4a9540b87ec0c1a61e65b4ec4dc0e80ca4d445423109b8ae

Z3 checked the target and exclusion of any different original assignment for all 1,728 formulas, including both extensions of each lifted target. Both Hessian constructions agreed entrywise on 3,456 matrices. The maximum eigenpair residual was below 1.56e-12 and the smallest absolute eigenvalue exceeded 0.000142. The 144 first-variant origin counts agreed with exact integer elimination. An independent bit-mask counter reproduced all 3,456 work, branch and conflict records, and the normal equations and held-out scores passed for 16 fits. The first validation attempt had assumed six inspections even for a scan ending in the first lifted clause; counting those early stops corrected the verifier without changing the experiment or its outputs.

The index is a measurement of the chosen relaxation at a chosen point. Here it did not reliably predict search work. This does not establish that all geometric features fail, and it makes no claim about P versus NP.
