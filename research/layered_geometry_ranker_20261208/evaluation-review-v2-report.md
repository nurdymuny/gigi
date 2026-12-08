# Independent evaluation review

Status: **pending**; 14/25 method/fold results verified.

The checker reads the frozen opened-development artifacts only. It does not fit, infer, restart workers, alter models or access fresh measurements.

Frozen run SHA-256: `62a1371af9311153eca2d78401ab46da6c4c9a916ea3118fb7044f4e5b32a4cb`.

Checks cover frozen source/input bindings, exact method/fold identity, nested roles and checkpoint choice, candidate axes, score hashes, external metrics and exact zero fallback. Final completion also requires all 1,280 external identities for every method and independent summary/interval/movement arithmetic.

| Fold | Method | Epoch | Queries | MRR@25 |
|---|---|---:|---:|---:|
| 0 | greedy | 2 | 256 | 0.850143455 |
| 0 | milp | 1 | 256 | 0.850946406 |
| 0 | selection_blind | 2 | 256 | 0.850989809 |
| 0 | unlinked | 1 | 256 | 0.850946406 |
| 0 | voracity | 2 | 256 | 0.850143455 |
| 1 | greedy | 4 | 256 | 0.859802827 |
| 1 | milp | 4 | 256 | 0.859802827 |
| 1 | selection_blind | 4 | 256 | 0.859872582 |
| 1 | unlinked | 4 | 256 | 0.861430432 |
| 1 | voracity | 4 | 256 | 0.859477307 |
| 2 | greedy | 2 | 256 | 0.843486624 |
| 2 | milp | 2 | 256 | 0.843486624 |
| 2 | voracity | 2 | 256 | 0.843486624 |
| 3 | greedy | 4 | 256 | 0.851248195 |
