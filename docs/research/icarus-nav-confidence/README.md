# Navigation confidence against a simulated aircraft

This directory records the preregistered local ArduCopter 4.5.0 experiment. Read [REGISTRATION.md](REGISTRATION.md) for the frozen design and preflight amendments and [RESULTS.md](RESULTS.md) for the result. No extra flights are needed to inspect the results.

## Replay the published observations

Python 3.12, `pymavlink==2.4.49` (used to decode the original DataFlash records). From this directory:

```sh
python -m pip install -r requirements.txt
python -m unittest -v test_score
python verify.py evidence
```

The independent verifier reconstructs the causal delivery windows and all six decisions, checks input pins and compares the exported CSV fields and summary counts. The independent Wasserstein calculation uses a common integer quantile grid; the native GIGI kernel merges the empirical quantile breakpoints. The scorer is shared for observation construction, so this is an independent check of the numerical rules and archived outputs, not a second independent DataFlash parser. The `evidence/SHA256SUMS` manifest pins the exported bytes; Git line-ending conversion is disabled for the evidence directory.

## Native Rust replay

The original run compiled the two pinned source modules (not rewritten versions) using `prepare_bridge.py`. `bridge/src/main.rs` is an explicitly narrow passive study adapter. It does not require or claim an ICARUS F Prime deployment, a GIGI HTTP deployment or a new engine verb. With access to the GIGI and ICARUS source checkouts at the pinned commits:

```sh
python prepare_bridge.py /path/to/gigi /path/to/icarus /path/to/scratch-bridge
cargo test --locked --manifest-path /path/to/scratch-bridge/Cargo.toml
cargo build --locked --manifest-path /path/to/scratch-bridge/Cargo.toml
python score.py evidence /path/to/scratch-bridge/target/debug/nav-confidence-bridge /path/to/replay --archived
```

Use `.exe` on Windows. Source hashes are in `evidence/source-pins.json`. ICARUS's source checkout is a prerequisite for this compiled route; the scalar replay does not require it. The original native tests and independent fixtures are archived. No standalone native executable is necessary for the scalar replay.

## Original collection (not needed for replay)

`collect.py` is the exact local Windows + Ubuntu WSL2 collector. Its input directory must contain the pinned, executable official `arducopter` binary and `copter.parm` from the registration. It starts a local isolated virtual quadrotor and uses MAVLink only to command the registered simulated mission and inject the registered simulator parameters. No advisory or scoring code enters that command path. The program uses a fresh `flights/<case>/` directory for each episode. It does not overwrite previous attempts. The source clock is the autopilot boot time; command event times use the most recent received `GLOBAL_POSITION_INT.time_boot_ms`, not an exact timestamp of a packet's receipt by the autopilot. The same convention is used for all cases.

The full original DataFlash logs are retained locally. They may contain incidental host/device identifiers; the archive instead supplies lossless JSON exports of the four registered scientific message streams (GPS receiver 0, POS, primary XKF4, SIM), compressed with gzip, plus original log hashes and collection receipts. The exports support all published scores and time alignments. They do not authenticate the full unshared raw flight log independently. All coordinates are simulator coordinates at a standard test site, not measurements of a real aircraft. No data from a real vehicle or patient/customer is present.

ArduPilot SITL sources: [firmware](https://firmware.ardupilot.org/Copter/stable-4.5.0/SITL_x86_64_linux_gnu/), [GPS simulator](https://github.com/ArduPilot/ardupilot/blob/53ad2c2a2c7e7ae220cd140013510459c4c2e6a4/libraries/SITL/SIM_GPS.cpp), [EKF3 log fields](https://github.com/ArduPilot/ardupilot/blob/53ad2c2a2c7e7ae220cd140013510459c4c2e6a4/libraries/AP_NavEKF3/LogStructure.h), [SITL state](https://github.com/ArduPilot/ardupilot/blob/53ad2c2a2c7e7ae220cd140013510459c4c2e6a4/libraries/AP_HAL_SITL/SITL_State.cpp).
