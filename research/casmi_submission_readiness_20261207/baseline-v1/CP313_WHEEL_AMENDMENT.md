# Python 3.13 wheel correction

7 December 2026. Kaggle preflight version 2 reached a Python 3.13 runtime. The
existing Python 3.12 wheel guard refused before reading competition measurements.
Notebook language metadata saying Python 3.12 was authoring metadata, not a
measurement of the execution environment.

Keep **RDKit 2026.3.3** unchanged. The already attached public dataset
[`metric/rdkit-2026-3-3-wheel`](https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel)
contains the required file at its root:

```text
rdkit-2026.3.3-cp313-cp313-manylinux_2_28_x86_64.whl
size:   37187145 bytes
sha256: 9a21f96d92c434c32a4c0d1cc6ebde5f0e57ddbbf24cbfbfd085a3a80e1ceab3
```

The public Kaggle file listing was rechecked in this task. The exact filename,
size and SHA-256 were independently read from the official
[PyPI RDKit release metadata](https://pypi.org/pypi/rdkit/2026.3.3/json).
Kaggle's listing establishes availability and matching size; the notebook must
still hash the mounted wheel before installation to establish byte identity.
No new dataset, local wheel download or upload is needed.

This wheel is for **CPython 3.13, x86-64 Linux with glibc 2.28 or newer**. Change
the explicit runtime/wheel contract and its expected hash, retaining a refusal
on unsupported interpreter/platform combinations. Do not use a blanket override
that tries to install a cp312 binary into cp313 or silently changes RDKit.

PyPI identifies the package as BSD-3-Clause and lists NumPy and Pillow as
dependencies. Preserve the wheel's notices; the generic `unknown` license field
on the metric dataset is not the component license. Offline installation can
use the verified mounted wheel with `--no-index --no-deps` after confirming those
dependencies exist. Keep the installed-version check at `2026.03.3`.

The earlier guard failed before the synthetic encoder preflight completed, and
the downloaded notebook readback has no executed outputs. It therefore does not
yet establish the runtime's PyTorch version, CUDA compatibility or numerical
parity. The existing `runtime_preflight.py` imports PyTorch and runs a fabricated
FPNet canary on CUDA; after this wheel correction, that is the relevant direct
test. Do not change PyTorch speculatively because the interpreter is 3.13. If the
installed build imports and the canary passes, record its actual version and
compare the resulting arrays with the local canary under the declared tolerance.

This is solely a runtime packaging correction. The checkpoint, fingerprint bit
selection, catalog, ranking heads, candidate policy and sealed-holdout boundary
are unchanged. No official spectra were read by this audit.
