# Memory-order correction to numerical replay

Bee Rosa Davis — 7 December 2026

The first F3 ranking run stopped at the byte-exact replay gate for the fold-0
B1-rich inner fit. Thirteen fold-0 pipelines had already been fitted and scored.
This correction therefore occurs **after partial fold-0 results were visible**;
it is not a pre-outcome amendment. No complete F3 result or new selection rule
was produced. The separate array-valued energy correction preceded every F3 fit.

The B1 rich representation selects columns through advanced indexing and is
Fortran-contiguous. The frozen fitter uses `np.array(matrix, copy=True)`, retaining
that memory order. The replay helper used `.copy()`, which defaults to C order.
Changing strides changes NumPy's reduction arithmetic during candidate centering.
The fitted head was sound; the replay was not applying precisely the same
floating-point operations. The observed failed replay differed in 13,370 score
values by at most 1.4210854715202004e-14. Reciprocal ranks were unchanged. Preserving
K order reproduced the fitted score hash exactly. See `replay-layout-diagnosis.json`.

The correction changes only numerical replay copying to explicit `order='K'`.
It leaves frozen feature arrays, fitted-model implementation, candidate lists,
folds, regularization grid, kappa, baseline offsets, selection rules and score
definition unchanged. The byte-exact gate remains strict. The original source,
partial outputs and failed-run log are retained.

`run_replay_ranking.py` installs the corrected replay helper without editing
`run_ranking.py`. It writes to `energy-v2/evidence-replay-v2`. Its base-protocol
freeze must match the original rejected ranking freeze byte-for-byte. The new
freeze additionally binds this amendment, correction source, tests, executed
source-removal control, independent audit, and the old partial-output hashes.
Completed fold-0 parameters, choices and scores must reproduce those original
partial receipts exactly before the corrected run is admitted.

The regression includes a deterministic F-order cancellation fixture and actual
synthetic listwise fits in both C and F order. Replacing K order with C order must
make the positive exact-replay assertion fail. The independent audit also retains
the fitter's input ordering while separately reconstructing centering, scales,
scores and stationarity. This fixes an audit implementation defect; it is not a
change chosen to improve molecule ranking.
