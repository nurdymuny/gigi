# Local Quantum+X feasibility packet

Public protocol: `REGISTRATION.md`, commit `2d647a62375c63ccdb48e74c038fc7aa052828a0` on `research/quantum-feasibility`. All result artifacts are initially local pending review. `RESULTS.md` reports the outcome and the negative feasibility verdict.

## Evidence

- `baseline-receipt.json`: three published benchmark gates and all ten IBM Krylov dimensions.
- `helike-replay.json`: pinned original finite matrices and separately recomputed weights.
- `panel.json`: first and only deterministic draw, SHA256 `5a144abcf19e1b00f3194d33eb039fa00fb0e5cf9852ce50de08a19a8546a171`.
- `engine/src/walks_original.rs`: the original GIGI primitive, verified byte for byte against the arithmetic-spectrum archive. `main.rs` is a study-specific signed-lift and trace adapter, not an engine deployment. `Cargo.lock` pins the offline local dependencies.
- `controls.json`, `results.json`, `statevectors-trotter.npz`, `statevectors-exact.npz`: all fixed-budget first-run observations. Statevector keys are case/parity/seed; columns are times 0 through 9. Computational basis uses little-endian bit index.
- `independent-audit.json`: independent permutation-operator matrices, exact characteristic-polynomial Newton sums, exact polynomial root and principal-minor checks, SVD-based Ritz comparisons, and totals from archived statevectors. `first-run.log` and `audit.log` are execution logs.
- `SHA256SUMS`: local-byte integrity manifest. The executable hash is separately in `results.json`.

## Reproduction (Windows, scratch copy)

Python 3.12 with NumPy, SciPy and SymPy, and Rust/cargo with the locked dependencies cached. The Git object database must include the two source pins in `REGISTRATION.md`; the scripts retrieve exact Git blob bytes, not worktree text files. No hardware or online endpoint is used. Execute in a fresh scratch copy inside a Git checkout, keeping original receipts and logs intact. The scripts deliberately refuse to replace existing receipts.

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B baselines.py
python -B helike_replay.py
python -B freeze.py
cargo build --offline --locked --release --manifest-path engine/Cargo.toml --target-dir engine/target
python -B study.py
python -B audit.py
```

`audit.py` can check the existing panel without running any new time evolution or native engine work; use a scratch copy without `independent-audit.json` to store its output. Timing fields need not match across machines. The fixed inputs, mathematical verdicts, and the published-reference tolerances should match.
