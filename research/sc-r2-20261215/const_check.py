"""Are the 6-digit constants passed to the R2 runs on the safe side of the R1.3 bounds? The receipts printed the bounds
rounded to nearest (f"{float(x.mid()):.6f}"). Safe means: v_J used <= the proven lower bound of min V_J, and beta used >=
the proven upper bound of max |d_n J|/(2J) on each face (a larger beta lowers the base form)."""
import sys, time
sys.path.insert(0, "scripts")
from flint import arb
import helike_sc_r1 as r1
from helike_sc_r1_jacobian import JacobianBounds
USED = {0.002: ("-0.000939", "0.046285", "0.003756"), 0.004: ("-0.001616", "0.071876", "0.005457")}
for key in (0.002, 0.004):
    M = r1.Model(key); JB = JacobianBounds(M)
    vj, bu, bv = (arb(x) for x in USED[key])
    t0 = time.time(); lb, best, nb = JB.vJ_lower()
    print(f"g2 = {key}: v_J >= {lb.str(20, radius=True)} (boxes {nb}, {time.time() - t0:.0f} s); used {USED[key][0]}; "
          f"safe (used <= bound): {bool(vj <= lb)}; slack {float((lb - vj).mid()):.3e}", flush=True)
    for face, b in (("u", bu), ("v", bv)):
        t0 = time.time(); ub, bp, nb = JB.beta_upper(face)
        print(f"g2 = {key}: beta_{face} <= {ub.str(20, radius=True)} (upper end {ub.upper().str(20)}; boxes {nb}, "
              f"{time.time() - t0:.0f} s); used {b.str(8)}; safe (used >= bound): {bool(b >= ub.upper())}; "
              f"slack {float((b - ub.upper()).mid()):.3e}", flush=True)
