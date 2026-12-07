# Public research inputs

The Git repository does not redistribute competition spectra, pretrained weights,
candidate fingerprints, fragment tables, or public notebook source. Fetch them
from their original sources using your own authorized Kaggle account. Do not
upload the local cache to this repository.

The optional ignored local review export copies selected measurements, derived
features, catalog rows and small source excerpts for inspection on this computer.
It is not a public release. These copies retain their original component terms;
the export is not a new license for the included source or data.

The spectrum-to-fingerprint architecture and chemistry helpers are by Ahmed
Berat Ozer, originally in `ahmedberatozer/casmi26-v3-models`; the structure and
fingerprint catalog is `ahmedberatozer/casmi26-v2-pool`. The mirror used here is
[Attributed v4g reproduction assets](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets).
Its aggregate dataset license is CC BY-NC-SA 4.0, with component-specific terms
that must also be respected. Attribution does not replace those terms.

The independently trained fold-excluded checkpoint, split and audit are from
[Fold-safe FPNet](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet)
by Dmitrii Gluzdov. Its documentation identifies noncommercial competition data
terms for the weights, original source terms for fingerprint bits and code, and
Apache-2.0 for added training/audit helpers. We load the original architecture
from a verified local download and use safe tensor-only checkpoint loading.

Scoring behavior is checked against the pinned official
[CASMI metric notebook](https://www.kaggle.com/code/metric/casmi-mean-reciprocal-rank),
with RDKit 2026.03.3. The local canonicalizer implements the published rule;
the parity script runs the downloaded official code's own tests.

[CASMI Fox Analog Propagation](https://www.kaggle.com/code/prvsiyan/casmi-fox-analog-propagation)
is an audited public end-to-end reference, not the name of our pilot model.
Downloading its source is not reproduction of its complete ensemble. Its
all-training-data components cannot supply an unseen-molecule local holdout.

GIGI and the Voracity reference are Bee Rosa Davis's existing software, used at
the pinned revisions recorded in the experiment evidence. No claim of invention
is made for fingerprint transformers, LambdaRank, QR, backward elimination,
swap search, ridge regression, or the official competition metric.
