# Fragment-explanation specification: source audit

The specification incorporates the pushed design review at GIGI commit
`10e43c986cb3628110860e15f0a8829e5cde6579`. The original review is preserved.

`sources.json` binds the reviewed source files, exact line anchors and workbench
revision. It is a source inspection, not proof that regenerating the candidate
fragment cache will reproduce it. Cache/match parity is an explicit F0 gate.

`check_design.py` enumerates the nine assignments in the abstract two-peak
example, checks its scores and the edge-removed optimum, and records the
alternate-initializer route that would defeat a naive end-to-end pair-removal
test. It loads no molecular data and is not a fragment-explanation implementation.
Run with Python 3.12; only the standard library is required:

```powershell
py -3.12 docs/research/evidence/fragment-explanation-spec-20261207/check_design.py
```

`design-check.json` records that algebra check. The full source-removal campaign,
chemical relationship validation, exact-oracle integration, graph feasibility,
and ranking comparisons remain requirements for future implementation. No
passing production tests, molecular effect or native engine deployment is
claimed. The fresh holdout was not accessed.
