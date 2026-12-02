# The mop's roll: parallel transport on the sphere of directions

Receipt for [The mop does not come back the same way](../../docs/research/the-mop-does-not-come-back-the-same-way-2026-12-02.md).
`transport.py` carries a mark around closed paths of a handle direction with no spin about the handle. It compares
the returned roll with the enclosed solid angle, on cones at 30, 45 and 60 degrees (once and twice around), a
figure eight with opposite lobes, one lobe, and a back-and-forth arc. It writes `transport.json` and exits 1 on a
miss above 1e-6 rad. Requires NumPy.

```text
python research/mop-holonomy-20261202/transport.py
```

The first run's "one lobe alone" case failed because the script wrote that lobe's predicted radius wrong (the
test, not the transport). It was corrected and the case passed.
