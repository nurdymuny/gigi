"""Is the prototype's binary64 rule byte-identical to the repository's routeB_m2c.symmetric_rule(4) in this
environment, and what does the prototype's exact audit give for it?

Run from the repository root:
    python research/routeB-quadrature-20261219/replay/rule_identity.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lattice-bridge-20261214"))
import numpy as np                                                                  # noqa: E402
import scipy                                                                        # noqa: E402
import routeB_m2c as MC                                                             # noqa: E402
sys.path.insert(0, str(HERE.parent))
import quadrature as Q                                                              # noqa: E402

L4, W4 = MC.symmetric_rule(4)
L4p, W4p = Q.binary64_rule()
print(f"environment: NumPy {np.__version__}, SciPy {scipy.__version__}")
print("prototype binary64 rule byte-identical to routeB_m2c.symmetric_rule(4):",
      np.array_equal(L4, L4p) and np.array_equal(W4, W4p))
print(f"exact audit, largest relative moment error through degree 7: {float(max(Q.audit_binary(7))):.6e}")
