# Running the Riemannian arm on a second machine

The study is registered in
[`docs/research/geometric-ranker-20261208/REGISTRATION-RIEMANNIAN.md`](../../docs/research/geometric-ranker-20261208/REGISTRATION-RIEMANNIAN.md).
Every query's result is deterministic. So two machines can each score half of the 1,280 queries, and the per-query
files can be merged before the report.

**This runs on the CPU only.** The work is NumPy distance integrals and RDKit bond-cut enumeration, and nothing
uses a GPU. A machine with a working `numba` runs the enumeration compiled, which is much faster. On the Mac,
`numba` cannot be built, and the same functions run uncompiled.

## 1. Get the code

```sh
git clone --branch feat/geometric-ranker-registration https://github.com/nurdymuny/gigi.git
cd gigi/research/geometric_ranker_20261208
```

## 2. Python packages

Use Python 3.11 or 3.12, with:

```sh
pip install numpy scipy pandas pyarrow rdkit numba
```

## 3. Point it at the data

Set these variables. The defaults are the Mac's paths.

| Variable | What | Example on Windows |
| --- | --- | --- |
| `CASMI_WORKSPACE` | The restored prepared workspace (`restore.py --destination ...`) | `C:\casmi-prepared-workspace` |
| `CASMI_RAW` | The folder holding the competition's `train.parquet` | `%LOCALAPPDATA%\DavisGeometric\voracity-casmi26\data\raw` |
| `CASMI_WORK` | Where per-query results go; create it new | `C:\casmi-work-fr` |

In PowerShell:

```powershell
$env:CASMI_WORKSPACE = "C:\casmi-prepared-workspace"
$env:CASMI_RAW = "$env:LOCALAPPDATA\DavisGeometric\voracity-casmi26\data\raw"
$env:CASMI_WORK = "C:\casmi-work-fr"
```

## 4. Run the parity gate first

```sh
py -3.12 fr_casmi.py parity
```

It must print `"pass": true`, with all four mismatch counts 0. This checks that your machine's
inputs and code produce exactly what the Mac's did. If it fails, stop and send me the output.

## 5. Run your shard

The Mac runs the even queries (shard 0 of 2). Run the odd ones:

```sh
py -3.12 fr_casmi.py run 16 1 2
```

The arguments are `workers shard of`. Use about as many workers as physical cores.

## 6. Merge and report (on either machine)

Copy every `CASMI_WORK\queries\*.npz` from one machine into the other's `queries` folder. Then run:

```sh
py -3.12 fr_casmi.py report
```

That computes the registered verdict and writes `fr-casmi-result.json`.

## What the run does not do

- It does not open the sealed reservation.
- It does not fit anything except the choice of β on each fold's inner training queries.
- It does not combine the distance with any other score.
