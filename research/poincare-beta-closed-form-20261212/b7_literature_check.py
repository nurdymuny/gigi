"""Post-hoc, NOT registered (12 Dec 2026): compare P with the classical degree-7 icosahedral map of Houghton-Manton-
Sutcliffe (Nucl. Phys. B 510 (1998) 507), as written by Battye-Houghton-Sutcliffe (J. Math. Phys. 44 (2003) 3543,
eq. 3.12): p7 = x^7 - 7x^5y^2 - 7x^2y^5 - y^7, q7 = x^7 + 7x^5y^2 - 7x^2y^5 + y^7. Equivariant maps 2 -> 2' are unique
up to scale and the embeddings of 2I in SU(2) are unique up to conjugation, so the two should agree up to unitary
changes of source and target. Unitary-invariant test: the distribution of |P| on S^3 (min/max and mean-square/max^2),
estimated on the same 400000 random points. Writes b7_literature_check.json."""
import json
from pathlib import Path

import numpy as np

r = np.random.default_rng(1)
s = r.normal(size=(400000, 4)); s /= np.linalg.norm(s, axis=1)[:, None]
x = s[:, 0] + 1j * s[:, 1]; y = s[:, 2] + 1j * s[:, 3]
b = 7 / np.sqrt(5)
P1 = y ** 7 + b * x ** 6 * y + 7 * x ** 4 * y ** 3 - b * x ** 2 * y ** 5
P2 = -x ** 7 + b * x ** 5 * y ** 2 - 7 * x ** 3 * y ** 4 - b * x * y ** 6
p = x ** 7 - 7 * x ** 5 * y ** 2 - 7 * x ** 2 * y ** 5 - y ** 7
q = x ** 7 + 7 * x ** 5 * y ** 2 - 7 * x ** 2 * y ** 5 + y ** 7
out = {}
for name, f in (("ours", np.sqrt(abs(P1) ** 2 + abs(P2) ** 2)), ("BHS", np.sqrt(abs(p) ** 2 + abs(q) ** 2))):
    out[name] = dict(min_over_max=float(f.min() / f.max()), meansq_over_maxsq=float(np.mean(f ** 2) / f.max() ** 2))
(Path(__file__).resolve().parent / "b7_literature_check.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
