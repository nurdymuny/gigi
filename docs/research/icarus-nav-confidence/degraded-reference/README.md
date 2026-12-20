# Degraded-reference replay

[Registration](REGISTRATION.md) and [results](RESULTS.md). This study uses the three archived ArduCopter SITL flights from the immediately preceding independent-range experiment. It is not a new flight simulation or an implementation of UWB, SLAM, visual odometry or a separate real-world survey. The 21 arms change only the synthetic measurement/reference model and its metadata.

## Independent replay (no flight or native binary needed)

From this directory with Python 3.12 and the parent dependencies installed:

```sh
python -m pip install -r ../requirements.txt
python -m unittest -v test_degraded
python verify.py ../independent-range/evidence evidence /path/to/empty/scratch
```

The verifier checks both SHA256 manifests, regenerates the 42 observation and separate truth ledgers from the pinned parent observations, checks the three shared-frame requests, and recomputes the prior scalar diagnostics and exact range/motion enclosure using `Fraction` arithmetic. All 2415 scored CSV rows and summary fields are compared, with integer quantities exact and floating quantities checked at stated numerical tolerance. The shared measurement generator and scoring functions are not a second independent decoder of the original DataFlash logs. The source study's complete scientific channels and original log hashes remain in its evidence directory.

## Native replay

The new `bridge` is a small Rust research adapter for the exact interval calculation. The prior ICARUS/GIGI bridge is the already pinned parent native executable; see the [original native replay instructions](../README.md) to build it from the two original source modules. It requires the pinned ICARUS and GIGI source checkouts. No service or cloud deployment is necessary.

```sh
cargo test --locked --manifest-path bridge/Cargo.toml
cargo build --locked --manifest-path bridge/Cargo.toml
python evaluate_degraded.py ../independent-range/evidence evidence /path/to/native-replay --prior /path/to/nav-confidence-bridge --witness bridge/target/debug/degraded-range-witness
```

Use `.exe` on Windows. These exact commands reproduce the 21 scored CSVs and results JSON with the recorded software environment. The inference path has no truth argument; only the synthetic generator and post-inference score/validation read it. The existing GIGI native W2 primitive was used for the prior score; the new interval arithmetic is an experimental adapter and not a released GIGI operation. The source pin and executable fingerprints are recorded in the evidence. No new flight collection was performed.

The flags `frame_trusted`, `translation_only`, anchor allowance, clock allowance, and relative packet matching are explicit assumptions. The hidden shared-frame and underdeclared-anchor controls intentionally falsify some of these; their results are not valid certificates under the mathematical assumptions. The speed-only fallback and deliberately uncompensated ablation are reported separately so that an apparently correct classification cannot be confused with proof of a valid present-time enclosure.
