# CASMI submission requirements checked on 7 December 2026

This is a preparation record, not a submission or a legal determination. The live
Kaggle pages were inspected in the signed-in browser. The Rules tab reported that
this account had already accepted the rules. No agreement was accepted, notebook
uploaded, data published, or prediction submitted in this inspection.

## Output and execution contract

The [competition overview](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview)
requires a code-notebook submission. CPU and GPU runs each have a nine-hour limit;
internet must be disabled. Publicly accessible external data and pretrained models
are permitted subject to the rules. The output filename is `submission.csv`.

The CSV has two required columns: `molecule_id,smiles`. Use one row for each distinct
test molecule, not one row per spectrum. The `smiles` cell contains at most 25
SMILES strings separated by semicolons, in descending preference. There must be
no missing/null IDs or predictions and no duplicate molecule IDs. Our preflight
will additionally enforce the exact expected ID set and valid, nonempty structures.
Those stricter checks prevent silent missing predictions or wasted ranks.

```csv
molecule_id,smiles
synthetic_001,CCO;CC(=O)O;c1ccccc1
```

This example is synthetic and is not a submission.

The [official metric notebook](https://www.kaggle.com/code/metric/casmi-mean-reciprocal-rank/notebook)
was version 14, notebook version ID 356184852, when inspected. It computes MRR@25:
only the first matching candidate contributes, with score 1/rank. No correct
candidate among the first 25 contributes zero. It strips stereochemistry before
tautomer canonicalization and compares the first InChIKey block. RDKit is pinned
to `2026.03.3` (`rdkit==2026.3.3` in package notation); this can change matching,
so do not silently substitute another version in local metric-parity checks.

The tab the user had open is this **scoring implementation**, not an inference
notebook for our model. Copying it alone would not generate molecule predictions.

## How a notebook becomes a submission

The [official notebook submission guide](https://www.kaggle.com/docs/competitions#submitting-from-a-notebook)
describes the sequence: attach the competition data, generate the CSV in
`/kaggle/working`, save a version with a complete run, then select Submit from
the saved notebook's output. A local CSV upload alone is not this competition's
submission route. Our notebook must calculate predictions from its mounted inputs
in that offline run; it cannot depend on Windows cache paths or a running GIGI
service on this computer. Notebook RAM, CPU and accelerator availability must be
checked in the actual editor before the runtime measurement.

## Dates and limits

The overview currently lists entry and team-merger deadlines of **7 December
2026, 23:59 UTC** (3:59 p.m. Pacific), and final submission on **14 December 2026,
23:59 UTC** (3:59 p.m. Pacific). The account already shows accepted rules, so no
new registration step was performed. The rules allow five submissions per day,
two final selections and teams of up to five. Recheck the live timeline before
an eventual submission.

## Rules that affect this implementation

The [competition rules](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/rules)
require restricted handling of competition data: noncommercial competition,
research and education uses are allowed; redistribution to nonparticipants is
restricted. Keep raw spectra, labels and candidate assets out of the public code
package. External assets need accessible provenance and compatible terms.

The winner license is listed as MIT. Foundational section 3.6 also requires
commercially permissive OSI licensing for incorporated open-source code. Public
competition-code sharing is directed to Kaggle's competition forum/notebooks;
private code sharing outside teams is prohibited. Human labeling or predicting
validation/test answers is prohibited. These are relevant implementation
constraints, not evidence that this account has violated them.

GIGI's PolyForm Noncommercial license and the CASMI workbench's lack of a standalone
license require a component-specific decision before we represent a package as
submission-ready. Do not automatically relicense GIGI or third-party assets.
Identify the exact owned inference files and dependencies, preserve third-party
notices, and obtain the owner's licensing decision for that concrete package.
Exceptions for pretrained models/data do not automatically cover source code.
Only the competition host can resolve an ambiguous rule application.

The live [Fox notebook](https://www.kaggle.com/code/prvsiyan/casmi-fox-analog-propagation)
showed Apache 2.0 at version 9 (script version 372747528), and the live
[v4g inference notebook](https://www.kaggle.com/code/ahmedberatozer/casmi26-v4g-inference)
showed Apache 2.0 at version 2 (script version 352984758). This verifies the
displayed notebook code licenses; it does not establish that every attached
checkpoint, candidate collection or cached historical version has those terms.

## Research isolation

The fresh local validation and test measurements are separate from Kaggle's hidden
scoring set. They remain sealed. Notebook construction and format tests can use
synthetic data and the already-opened development cohort. Do not mount the fresh
holdout cache, train through it, or include truth-bearing research `groups.json`
files in an inference package. No official test spectra were inspected in this
preparation task.

## What this check does not establish

- It does not certify the license of every baseline asset or upstream notebook.
- It does not establish Linux/Kaggle dependency compatibility or nine-hour runtime.
- It does not export a production head from the five development folds.
- It does not show a Voracity-specific ranking advantage or authorize a submission.

The readiness scaffold and diagnosis are local research artifacts. Keep any
future license change, publication, data upload and competition submission as
explicit actions on a reviewed package.
