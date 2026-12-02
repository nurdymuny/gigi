# Charge parity at the By Enough tie

Receipts for [The arrow has charge one](../../docs/research/the-arrow-has-charge-one-2026-12-02.md).

`halfturn.py` builds the published j = 0 form `A = H + G G^T` (t = 3, y = 1.5) with the unmodified builder in
`scripts/` after checking both source hashes. It evaluates x = -3, x = -5 and the archived lower crossing, and
checks four gates. Only the co-rotation commutes (S1). The lowest doublets carry charges 2 and 1 (S2). The
half-turn acts as (-1)^q on them (S3). The half-turn splits the merged tie cluster 2 + 2, with its +1 half equal
to the analytic Helike plane (S4). It writes `halfturn.json` and exits 1 on a failed gate.

The first run of this check came before its registration; this receipt reproduces it and says so in its JSON.
`cubic.py` runs the cubic-coupling test registered in that note (controls C0-C2, Q1, Q2) and writes `cubic.json`;
results are in [Helike touches her rival at cubic order](../../docs/research/helike-feeds-her-rival-results-2026-12-02.md).

`edge.py` runs the registered edge test and writes `edge.json`; results are in
[She reaches her edge sooner](../../docs/research/does-she-reach-her-edge-sooner-results-2026-12-02.md).

`upper.py` runs the registered upper-edge test (`upper.json`); `upper_posthoc.py` is the labelled post-hoc
three-level analysis (`upper_posthoc.json`). Results: [The upper edge softens](../../docs/research/the-upper-edge-softens-results-2026-12-02.md).

`sectors.py` runs the registered every-sector test (`sectors.json`). Results:
[Every sector at the top edge](../../docs/research/every-sector-at-the-top-results-2026-12-02.md).

```text
python research/charge-parity-20261202/halfturn.py
python research/charge-parity-20261202/cubic.py
python research/charge-parity-20261202/edge.py
python research/charge-parity-20261202/upper.py
python research/charge-parity-20261202/upper_posthoc.py
python research/charge-parity-20261202/sectors.py
```

Requires NumPy and SciPy. No GIGI engine, service or model code is changed.
