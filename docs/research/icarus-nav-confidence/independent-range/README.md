# Independent range verification pilot

[Registration](REGISTRATION.md) and [results](RESULTS.md). Three fresh local ArduCopter SITL episodes; six scored replay arms. The range observations are a synthetic, independently anchored horizontal measurement model added to the simulator logs. The native range witness is a research adapter, not an installed GIGI verb or an autopilot controller.

## Reproduce from the archived channels (no flight)

Python 3.12 with the requirements in the parent study:

```sh
python -m pip install -r ../requirements.txt
python -m unittest -v test_range
python verify.py evidence /path/to/empty/scratch
```

The verifier checks the evidence SHA256 manifest, regenerates all compressed ledgers from the scientific channels, checks the shared-reference requests and runs independent scalar reference rules for both adapters. `reference.py` uses `Fraction` and centered normal equations; its exact geometry is independent of the native Rust code. `evaluate.py` uses the existing scalar ICARUS/W2 replay from the parent study for the historical comparison. Both paths share the registered causal observation builder and final scoring code; the independent check does not claim a second DataFlash decoder or independent sensor model. It verifies the measurements and exact range arithmetic against model truth only after inference.

## Native replay

The exact range witness can be built directly:

```sh
cargo test --locked --manifest-path bridge/Cargo.toml
cargo build --locked --manifest-path bridge/Cargo.toml
```

For the prior bridge, follow the parent study's [native replay instructions](../README.md). It requires the pinned ICARUS source checkout and GIGI source checkout, not a deployed service. The extracted original module hashes are included in `evidence/prior-source-pins.json`. Then invoke:

```sh
python evaluate.py evidence /path/to/replay --prior /path/to/nav-confidence-bridge --witness bridge/target/debug/range-witness
```

Append `.exe` to executable paths on Windows. The six result CSVs and RESULTS.json reproduce byte for byte in the tested environment. The scalar verifier tolerates small floating-point differences while requiring the exact integer and rational witnesses and the reported decisions to agree. It regenerates the observation ledger, not a new flight.

## Original collection and archive scope

`collect_range.py` calls the parent collector with an optional simulator-fault override for the new longitude fault. The original mission, preflight checks and other cases are unchanged. The original simulator executable, default parameters, log clock and home are pinned in the parent registration and each receipt. Run under Windows + Ubuntu WSL2 using a fresh input directory with those two pinned files and the parent dependencies. It accepts `nominal`, `gps_bias`, `gps_bias_east`. `generate.py` accepts that collection directory and creates the separated observation and truth archives. No additional collection was required for the reported result.

The three full DataFlash logs remain local and are fingerprinted in the receipts. As in the first pilot, the public archive includes the lossless scientific channel exports of POS, GPS receiver 0, primary XKF4 and SIM, not incidental host/device records. There are also six compressed observation ledgers and six separate truth ledgers. The generated range model is deterministic given the recorded SIM coordinates, anchor configuration, fixed seeds and declared perturbation. `verify.py` verifies their byte identity from the scientific channels. It does not authenticate the unshared raw DataFlash logs independently. No real-flight or customer data is used.
