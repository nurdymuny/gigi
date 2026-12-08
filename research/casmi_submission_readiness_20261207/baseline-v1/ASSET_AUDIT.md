# Baseline inference assets and runtime audit

Read-only source audit, 7 December 2026. This records the assets for the small
fold-0 FPNet baseline adapter, not the full Fox ensemble. No data, weights or
notebook were uploaded; no competition prediction was generated or submitted.
No fresh local holdout measurements were opened.

## Use existing public datasets

The original candidate and architecture datasets, the fold-safe checkpoint
dataset and the metric author's wheel dataset were accessible through the
authenticated Kaggle **read-only** API during this audit. Their file names and
sizes match the local assets used by the research pipeline. Attach these sources
directly; there is no need to upload another 1.5 GB copy of the local cache.

| Logical root | Kaggle dataset source | Required paths |
|---|---|---|
| `pool` | [`ahmedberatozer/casmi26-v2-pool`](https://www.kaggle.com/datasets/ahmedberatozer/casmi26-v2-pool) | `pool_meta.parquet`, `pool_fp.npy`, `pool_frag_mass.npy`, `pool_frag_off.npy` |
| `models` | [`ahmedberatozer/casmi26-v3-models`](https://www.kaggle.com/datasets/ahmedberatozer/casmi26-v3-models) | `code/casmi/chem.py`, `fpnet.py`, `spectra.py`, `frag.py` |
| `folds` | [`dmitriigluzdov/casmi26-fold-safe-fpnet`](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet) | `fpnet_fold0.pt`, `fp_bits.npy`, `MODEL_INPUTS.json` |
| `wheels` | [`metric/rdkit-2026-3-3-wheel`](https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel) | `rdkit-2026.3.3-cp312-cp312-manylinux_2_28_x86_64.whl` for a CPython 3.12 x86-64 Linux runtime |

The original dataset roots differ from the aggregate mirror's nested layout.
Resolve them explicitly. Common Kaggle mount layouts are
`/kaggle/input/<slug>` and `/kaggle/input/datasets/<owner>/<slug>`; detect and
validate the actual mount instead of assuming either. Attaching a dataset mounts
its additional files too. The inference reader must use an explicit allowlist;
the table is the required payload, not the total size of the mounted datasets.

The original sources avoid interpreting the aggregate mirror's CC BY-NC-SA
collection label as the license of every component. The mirror is still useful
as a historical checksum record. It is not needed for this package.

## Required payload and checksums

Pool/module hashes below come from the already-used local publisher manifest,
`voracity-casmi26/outputs/public-baseline/assets-docs/MANIFEST.json`.
The checkpoint and bit hashes come from `MODEL_INPUTS.json`. This audit checked
live public file names and sizes; it did not redownload and hash all 1.5 GB.
The eventual notebook must verify the mounted bytes against these hashes.

| Root/path | Bytes | SHA-256 |
|---|---:|---|
| `pool/pool_meta.parquet` | 36,692,358 | `82b8c40315611289b9a4004b3af18d6d3402b3cd5baa4ee5723da07b7e2f6bb0` |
| `pool/pool_fp.npy` | 908,986,707 | `f02d91eeb4e2be5687ce678c199aa09a3acda1e821478372fc23fd1c7edf55e8` |
| `pool/pool_frag_mass.npy` | 357,116,708 | `9afbdc02856b287e06e6c9f61a9f0032b2dd53b20557942c1d00542d9c490ffc` |
| `pool/pool_frag_off.npy` | 5,685,744 | `354015a6eab8b6762f9124384e959d606e961c35b999d1b088153d69538765e7` |
| `models/code/casmi/chem.py` | 12,328 | `99474f23d8a67040b0c0f8c70e73592a6f7f656f50103e350ca473451e2169f1` |
| `models/code/casmi/fpnet.py` | 9,551 | `0ea6e372d1f045a877d350234c2ccf5d93fdd98cb23bd4c22376bf7e99547608` |
| `models/code/casmi/spectra.py` | 10,057 | `e2481761cdfb2515e8a945751f85f6b9e885680a8e974d7ac35c78bbf279ae74` |
| `models/code/casmi/frag.py` | 11,172 | `809f5582494cee4cf6dcace4b04699b8427e81022b78d42162cc0239a57773de` |
| `folds/fpnet_fold0.pt` | 198,789,484 | `ddf6eaaa8e541a16e3f0357ed30f0346e529054f75d5619aedb6024dcb1bd7f0` |
| `folds/fp_bits.npy` | 41,032 | `c3869e86449d6fed6e79e9655f8a7d35bd55c3138ecddfc1dae5072627e78677` |
| `folds/MODEL_INPUTS.json` | 910 | `672a9a9c9a00c191c84faba8a1c8e2555969644e09d70844851de04f7889b6ef` |
| `wheels/rdkit-2026.3.3-cp312-cp312-manylinux_2_28_x86_64.whl` | 37,188,323 | `c69a40ad52a2489cf592d55b41f5f6fa482f028341c038f3ed7d6b46834d1d3d` |

The four pool files total **1,308,481,517 bytes**. Those files, the checkpoint,
bit-index file, 910-byte input contract and four modules total **1,507,356,051
bytes**, excluding the fitted ranking head, wheel and ordinary Python runtime.
The wheel adds about 37 MB. The input-contract hash above was computed directly
from the local file during this audit. Verify that exact byte hash too; merely
trusting the hashes the contract names is insufficient.

The wheel checksum and BSD-3-Clause declaration were read from the exact
[PyPI release metadata](https://pypi.org/pypi/rdkit/2026.3.3/json). Kaggle lists
the same filename and size. Their byte identity still needs a mounted-file
hash check before installation. The Kaggle dataset's generic license field is
`unknown`; that is not a replacement for the wheel's own RDKit notices.

## License findings from the actual source cards

The previous readiness table left the original `casmi` code terms unresolved.
The live **original** v3 dataset description resolves that point: the card's
13 October update releases all source code under `code/` written by Ahmed Berat
Özer under MIT, and includes the complete MIT license with his 2026 copyright.
The four modules here fall under that description. Preserve that notice when
copying any source; importing the mounted originals avoids unnecessary copying.
Do not confuse the separate Apache-2.0 notebook license with this MIT grant.

The original pool card states that it contains no code and was built from the
competition training data and COCONUT, with COCONUT attribution under CC BY 4.0.
The fold-safe card retains noncommercial competition-data terms and attribution
for its checkpoint; its training/evaluation/audit helpers are Apache-2.0.
Copied bit indices retain their original source terms.

The hosts' [discussion 745072](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072)
provides a material clarification. David Healey's 9 October comment says the
noncommercial restriction was intended for test data and permits assets whose
only such restriction comes from the open training compilation. Marie Killian's
14 and 27 October replies require the original training code and permitted
training data for shared weights in a winning package. She explicitly rejects
weights lacking their original training code as a prize-eligible component.

That is a reason to retain the **fold-safe checkpoint**, whose public source
includes `train_fpnet.py`, `train_fivefold.py`, split/audit files and manifests.
This audit confirmed those public files exist and inspected the local fold-0
input contract; it did not reproduce the third party's training execution.
The local `train_fpnet.py` SHA-256 is
`46b4dceebb2badeac78e0d5e55849169f5bef8da70a3adf1a7431fe34e603312`;
the local `MANIFEST_FIVEFOLD.json` SHA-256 is
`1ee36e9b73172efd5f1cc90655949695718ffab5b258efe22f9d06ec8a13ff84`.
Do not silently load the all-training-data `fpnet_0.pt` or `fpnet_1.pt` from the
v3 architecture dataset instead. They are different weights, have different
evaluation provenance, and are the kind of missing-training-code case discussed
by the hosts.

No GIGI engine binary or source is necessary for this baseline adapter. Its
PolyForm license therefore need not become an inference-package dependency.
The new owned adapter, notebook and exported ranking head still need a concrete
owner-approved distribution license before public release or representation as
an MIT winner package. This audit grants no license and does not treat the
ongoing private preparation as blocked by that future decision. Finish the
exact file manifest first. Do not relicense the whole GIGI repository or third
party assets.

### Reproducible source-description receipts

These are SHA-256 hashes of the exact UTF-8 `description` values returned by
Kaggle's `get_dataset_metadata`, not hashes of rendered HTML or changing view
counts. Source IDs help disambiguate renamed datasets.

| Source | Dataset ID | Description SHA-256 |
|---|---:|---|
| original pool | 12114353 | `24c7825cb009319816ad2aa693f529682689d3d25201195fc87fc3f57238d705` |
| original v3 models/code | 12122643 | `10589e42e0ac54252ccffd3c9152563eeb4f6e183271671bcb491054b1969b57` |
| fold-safe FPNet | 12294307 | `cd2ec14d458d15ae2901015cde50bb0116544bf5204470023094848c61ad5607` |
| metric wheel | 11951175 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty description) |

Host-comment receipts hash the exact UTF-8 HTML `content` returned by the
read-only discussion API. All are in discussion 745072.

| Comment ID | Author/date (UTC) | Content SHA-256 |
|---|---|---|
| 3536169 | David Healey, 2026-10-09 | `20c42a29a1bb726d97b6d8f582ce7807a2e174bf97dacd6efb232c4d9e5308a5` |
| 3538730 | Marie Killian, 2026-10-14 | `55c989082e951a3146b033b527a08e463a88ee7d00e34f1d330cbee18e3d372e` |
| 3545813 | Marie Killian, 2026-10-27 | `e8f0ad56f46dba008a4aa21f90c8d3d7b6ae360ce1c31c87ab20f236cc108243` |
| 3545817 | Marie Killian, 2026-10-27 | `0d5e866ca5d2b4e0af9dc30e6325c96a3199ca7ee3a638be17ba84920d14c022` |

## Runtime and data boundaries

The four modules import NumPy, PyTorch, Numba and RDKit; the Parquet adapter also
needs pandas/PyArrow. RDKit declares NumPy and Pillow dependencies. A frozen
linear-head inference path does not need the training optimizer or an external
GIGI service. If the notebook uses SciPy for another purpose, declare that actual
dependency instead of assuming the research environment is minimal.

The local Windows environment uses Python 3.12, RDKit 2026.3.3, NumPy 2.4.0,
Numba 0.68.1/llvmlite 0.50 and a PyTorch 2.11 development CUDA build. This is not
a verified Kaggle Linux environment. Inspect the actual mounted runtime first:
CPython version, architecture, glibc, NumPy/Numba/llvmlite compatibility, PyTorch
and CUDA. The wheel named above is for **cp312, manylinux 2.28, x86-64** only.
The public wheel dataset also has cp310, cp311 and cp313 files. Switching wheels
requires matching the runtime and declaring/checking the corresponding hash.

If RDKit needs installation, use the verified local wheel with network disabled
and `--no-index --no-deps` only after confirming NumPy/Pillow are present. Pin
and verify the installed version before identity canonicalization. Do not
silently downgrade RDKit to whatever ships with the image.

Do not ship the research `official-train-identities.parquet` merely to save
canonicalization work. Candidate identities can be derived from permitted pool
SMILES using the official stereo-before-tautomer procedure, cached only by
candidate structure and RDKit contract. Avoid the upstream `chem` score-key
shortcut unless exact official-procedure parity is established. The local
training-truth cache, cohort CSVs, `groups.json`, encoder outputs and fresh
holdout folders are not inference dependencies.

The public attached datasets contain extra training/panel metadata. An explicit
inference allowlist should not open those files. Read only measured competition
input columns and the permitted model/catalog files, plus the frozen owned head.
Group unseen inputs by `molecule_id`, not a known answer identity.

## CLI capabilities verified from the installed implementation

`kaggle kernels push --no-run` saves without execution. **Without `--no-run`,
push defaults to saving and running.** Metadata supports `dataset_sources`,
`competition_sources`, `kernel_sources`, private visibility, internet/GPU flags,
and an accelerator override. The implementation forwards the listed public
dataset handles, so attaching these assets does not require uploading copies.

Read-only `kernels pull`, `kernels status`, `datasets files`, dataset metadata
and discussion reads are available. CLI reads initially hit the restricted
Windows interpreter boundary and succeeded under narrowly scoped read-only
execution; the initial launcher message was not evidence of a missing Python
installation. UTF-8 output was needed to read full discussion comments.

No Kaggle runtime was launched in this audit. No nine-hour runtime claim, GPU
availability claim, mount-byte parity claim or final eligibility certification
is made. The remaining engineering proof is an offline Linux inference run,
opened-development parity, complete-input CSV validation and measured runtime
with a conservative margin.

## Empty candidate lists require an explicit policy

The cached official metric (`casmi-mean-reciprocal-rank.source.py`, lines
284-292) strips and splits submitted guesses and raises `ParticipantVisibleError`
when a molecule has no guesses. An empty 10-ppm candidate list can therefore be
a legitimate research outcome but cannot silently become an empty submission
cell. The existing strict export refusal is appropriate until a declared policy
handles this case.

There is relevant public precedent, but it is a **different retrieval policy**:
the frozen notebook embedded in the cached
`analog-propagation-casmi-2026-baseline.source.py` (`FROZEN_B64`, outer line 263)
contains `ENG_FILES['pv.py']` with `PPM_WIN=10` and `PPM_FALLBACK=30`; its embedded
`casmi_engine.py`, line 365, retries a 30-ppm pool window only when the 10-ppm
window is empty. These nested strings were decoded and read statically, never
executed. This establishes an existing method to examine, not measured success
of a 30-ppm fallback on this project's empty cases.

The separate cached cosine baseline, `mass_fallback` at line 1086, expands much
further and eventually pads with a fixed molecule if necessary. That behavior
is not an honest substitute for validating a measured-mass fallback here. Do
not copy arbitrary padding, sample answers or invalid abstention strings.

A finite, declared expansion would need a shared candidate policy for every
compared ranker, recorded fallback counters, synthetic controls and an opened
development audit. Keep the original 10-ppm research receipts immutable and
label the new output as an amended retrieval baseline. If a bounded policy
still produces no valid candidates, report the unresolved coverage failure
before running a submission instead of inventing a guess.
