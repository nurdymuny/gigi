# First runnable Kaggle baseline — 7 December 2026

This is a deployment calibration of the existing B0 pipeline. It introduces no
new fragment search, candidate catalog, mass window, learned representation or
ranking hyperparameter. The fresh local validation and test measurements stay
sealed. The notebook reads only the competition's inference spectra through an
explicit measured-column allowlist.

## Frozen deployment choice

- Use the published fold-0 FPNet checkpoint already used by the development
  study, with its existing single-spectrum and merged-spectrum preprocessing.
- Preserve the 710,701-entry candidate pool, 10-ppm neutral-mass retrieval,
  official RDKit identity deduplication and eight evidence features.
- Average the scores from the five existing outer-fold B0 ranking heads with
  equal weights. Do not refit, select a head on Kaggle results, or average rank
  positions. This is a deployment ensemble, not the out-of-fold evaluation:
  replay each held-out head to verify the published development result, but do
  not report the ensemble's score on its partially seen training molecules as
  a new validation score.
- Keep the encoder fixed. The five ranking heads do not mean five encoders.
- Resolve score ties by canonical candidate identity, as in the experiment.
- No fragment augmentation is included in this first run. It establishes the
  anchor for a subsequent separately frozen comparison with the same inputs.

## Gates before an official submission

1. Test the adapter and head export; remove safeguards in isolated copies and
   require the intended tests to fail.
2. Replay candidate identities, feature vectors and per-fold B0 scores on opened
   development data. Independently check fresh encoder inference against the
   existing cache on a predetermined development subset, reporting numerical
   differences and any ranking changes rather than requiring cross-device byte
   identity.
3. Verify source and asset hashes before loading; use tensor-only checkpoint
   loading. Do not ship the research loader, query identities, truth masks,
   training spectra or fresh holdout data.
4. Run the private notebook offline with the existing public candidate/model
   datasets attached, using the official RDKit version. Record cold-start time,
   environment, actual input coverage and the exact CSV contract result.
5. Resolve the component-specific license decision for the concrete owned code
   package before submission. Existing GIGI and third-party licenses do not
   change as a consequence of this preparation.
6. Preserve the notebook version and output hashes used for the official score.
   Treat the public leaderboard as feedback, not an untouched validation set.

There is no leaderboard result at the time this plan is written. No Kaggle
feedback will be used to change this baseline before its first submission.
