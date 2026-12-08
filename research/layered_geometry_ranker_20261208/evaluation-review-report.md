# Independent evaluation review

Status: **failed**; 1/25 method/fold results verified.

The checker reads the frozen opened-development artifacts only. It does not fit, infer, restart workers, alter models or access fresh measurements.

Frozen run SHA-256: `329e06457dcfd7ebe452590aece7a4ba30aa2534170ca9356283d46319fa95a6`.

Checks cover frozen source/input bindings, exact method/fold identity, nested roles and checkpoint choice, candidate axes, score hashes, external metrics and exact zero fallback. Final completion also requires all 1,280 external identities for every method and independent summary/interval/movement arithmetic.

Failure: AssertionError: ranking-worker-b.log: Traceback (most recent call last):

| Fold | Method | Epoch | Queries | MRR@25 |
|---|---|---:|---:|---:|
| 0 | greedy | 2 | 256 | 0.850143455 |
