"""UNREGISTERED exploratory checks for the review (not part of the study's record).

Question: is the hypothesis x_i != x_(i+2) (every window) needed for kernel rigidity?
  * x=(1,1,2): period three with two equal NN couplings, a=(5,5,3) at t=1.
  * x=(1,1,3): a=(6,6,8/3) at t=1 (second two-equal example).
  * x=(1,2,1,3): period four, degenerate windows at alternate positions.
  * x=(1,2,4): generic period three, a=(8,9/2,11/4) -- covered by the theorem (consistency check).
Ring kernels at the critical point t=1 from the global matrix; open-chain kernels by k.
"""
import sys
sys.path.insert(0, '.')
from indep import ring_kernels, open_kernels, a_from_x, log
from fractions import Fraction as Fr

for x in [(1, 1, 2), (1, 1, 3), (1, 2, 4)]:
    log("a-cell from x", x, "->", [str(v) for v in a_from_x(list(x))],
        "| period-3 boundary check sum t/(a-t) at t=1:", sum(1 / (v - 1) for v in a_from_x(list(x))))
    ring_kernels(f"x={x}", x, [6, 9])
    ring_kernels(f"x={x}", x, [12])
    open_kernels(f"x={x}", x, range(4, 10))
x = (1, 2, 1, 3)
log("a-cell from x", x, "->", [str(v) for v in a_from_x(list(x))])
ring_kernels(f"x={x}", x, [8])
ring_kernels(f"x={x}", x, [12])
open_kernels(f"x={x}", x, range(4, 10))
