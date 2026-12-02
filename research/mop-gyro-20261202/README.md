# Mop gyroscope test

Analysis code for [Does my wrist pay for the mop's twist?](../../docs/research/mop-gyroscope-prereg-2026-12-02.md),
committed with the registration and before any recording. `analyze_gyro.py --self-test` checks it on exact
synthetic cone strokes: the solid angle is recovered to 0.02 degrees, and the identity roll = solid angle + spin
holds to 1e-13 degrees with no spin (5e-3 with a constant spin). Recordings and results will be added here.
