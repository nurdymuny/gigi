"""Which widths the signed comparison D.11 needs, in the cell family (D.38) of The Lowest Note.

Registered before running in docs/research/which-widths-the-signed-comparison-needs-registration-2026-12-28.md
(predictions P1-P6). The engine is X_of from lowest_note_d11_shells.py, unchanged, with one controlled
substitution: below the cell argument U_FREEZE = 0.005 the radial basis cannot resolve the oscillator, so a cell's
levels are taken at U_FREEZE and its slopes are scaled linearly to zero (the slope vanishes at u = 0). The 'inputs'
stage checks that moving U_FREEZE to 0.01 does not change any registered number.

A shell's drop, in units of the whole (D.13) allowance a*/4 = 2^-90, is tau int_0^g [Delta X]_- dy. For a cell of
width lam it is computed in the cell's own variable u = lam y, dy = du/lam, so a large width cannot hide its
compression between grid points; the other cells sit at y = u/lam.

Usage: python3 -I lowest_note_d11_widths.py [inputs|p1|p3|p4|p5|p6|all]
"""
import sys, math
from functools import lru_cache
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import lowest_note_d11_shells as S
from lowest_note_d11_lattice import cell_sector

TAU = S.TAU                         # 40 log 2
UNIT = 2.0 ** -90                   # whole (D.13) allowance a*/4
F = (math.sqrt(33) - 3) / 2         # the exceptional fast label of Theorem D.16
SLOW = [(1.0, 1.0), (1.0, 1.0)]     # the two slow cells: three retained excitations at gap 2
U_FREEZE = 0.005
_raw_cell_levels = S.cell_levels

@lru_cache(maxsize=None)
def _levels(u, ufreeze):
    if u < ufreeze:
        base = _levels(ufreeze, ufreeze)
        return tuple((e, s * u / ufreeze, L) for (e, s, L) in base)
    return tuple(_raw_cell_levels(u))

def frozen_levels(u):
    return _levels(float(u), U_FREEZE)

S.cell_levels = frozen_levels       # X_of looks the name up at call time
_X_raw = S.X_of

@lru_cache(maxsize=None)
def _X_cached(cells, y, ufreeze):
    return _X_raw(list(cells), y)

def X_of(cells, y):
    """X_of with the frozen levels, cached on (cells, y, U_FREEZE)."""
    return _X_cached(tuple(cells), float(y), U_FREEZE)

def ugrid(U, du=0.002, ufine=1.5, ncoarse=40):
    """Fine grid on [U_FREEZE, min(U, ufine)], then log-spaced to U."""
    top = min(U, ufine)
    n = max(2, int(round((top - U_FREEZE) / du)) + 1)
    g = np.linspace(U_FREEZE, top, n)
    if U > ufine * (1 + 1e-12):
        g = np.concatenate([g, np.geomspace(ufine, U, ncoarse + 1)[1:]])
    return g

def shell_drops(base, added, lam, g, du=0.002):
    """Drops of the shells made by adding the cells in 'added' one by one (all at width lam) to 'base',
    integrated in u = lam y up to lam g. Returns per-shell drops (allowance units) and the grid with cumulatives."""
    us = ugrid(lam * g, du)
    ys = us / lam
    cells = [base + [(om, lam) for om in added[:k]] for k in range(len(added) + 1)]
    Xs = np.array([[X_of(c, y) for y in ys] for c in cells])
    d = np.diff(Xs, axis=0)                                  # shell increments Delta X_m at each y
    integrand = TAU * np.maximum(-d, 0.0) / lam / UNIT       # per du, allowance units
    cum = np.concatenate([np.zeros((len(added), 1)),
                          np.cumsum(0.5 * (integrand[:, 1:] + integrand[:, :-1]) * np.diff(us), axis=1)], axis=1)
    return cum[:, -1], us, cum

def radial_gap(u):
    w, _ = cell_sector(2 * u, 0, nlev=3)
    return w[1] - w[0]

def delta_min():
    us = np.linspace(0.4, 0.8, 401)
    gaps = np.array([radial_gap(u) for u in us])
    i = int(np.argmin(gaps))
    a, b = us[max(i - 1, 0)], us[min(i + 1, len(us) - 1)]
    r = (math.sqrt(5) - 1) / 2
    c, dd = b - r * (b - a), a + r * (b - a)
    for _ in range(60):
        if radial_gap(c) < radial_gap(dd): b, dd = dd, c; c = b - r * (b - a)
        else: a, c = c, dd; dd = a + r * (b - a)
    u0 = (a + b) / 2
    return u0, radial_gap(u0)

U0, DMIN = None, None
REG_DMIN = 1.55399                  # the coarse-grid value written into the registration (step 0.02 in u)

def W_pred(om):
    return 2.0 ** (90 - 40 * om * DMIN)

def stage_inputs():
    global U0, DMIN
    U0, DMIN = delta_min()
    print("inputs")
    print(f"   radial singlet gap of the unit cell: minimum {DMIN:.6f} at u = {U0:.5f}")
    print(f"   predicted threshold omega_c = 2.25 / Delta_min = {2.25 / DMIN:.5f}")
    print(f"   W(f) = {W_pred(F):.3f}, W(1.5) = {W_pred(1.5):.4f}, W(2) = {W_pred(2.0):.3e} allowances (f = {F:.6f})")
    for uf in (0.005, 0.01):                                 # freeze check on a registered number (P1 at f)
        global U_FREEZE
        U_FREEZE = uf
        dr, _, _ = shell_drops(SLOW, [F], 1e4, 3.0 / 1e4)
        print(f"   freeze check: U_FREEZE = {uf}: worst-case f-shell drop (lam = 1e4, U = 3) = {dr[0]:.6f}")
    U_FREEZE = 0.005

def stage_p1():
    print("P1/P2: worst case over widths (lam = 1e4, U = lam g = 3) against W(omega) = 2^(90 - 40 omega Delta_min)")
    oms = np.round(np.arange(1.30, 1.6001, 0.02), 4)
    meas = []
    for om in oms:
        dr, _, _ = shell_drops(SLOW, [om], 1e4, 3.0 / 1e4)
        meas.append(dr[0])
        wr = 2.0 ** (90 - 40 * om * REG_DMIN)
        print(f"   omega = {om:.2f}: measured {dr[0]:.5g}, predicted {W_pred(om):.5g} (refined Delta_min), ratio {dr[0] / W_pred(om):.4f};"
              f" with the registered 1.55399: {wr:.5g}, ratio {dr[0] / wr:.4f}")
    meas = np.array(meas)
    ok1 = bool(np.all(np.abs(meas / np.array([W_pred(o) for o in oms]) - 1) <= 0.25))
    ok1r = bool(np.all(np.abs(meas / np.array([2.0 ** (90 - 40 * o * REG_DMIN) for o in oms]) - 1) <= 0.25))
    k = int(np.where((meas[:-1] >= 1) & (meas[1:] < 1))[0][0])
    t = math.log(meas[k]) / (math.log(meas[k]) - math.log(meas[k + 1]))
    oc = oms[k] + t * (oms[k + 1] - oms[k])
    print(f"   P1 (all ratios within 25%): refined {'PASS' if ok1 else 'FAIL'}, registered value {'PASS' if ok1r else 'FAIL'}")
    print(f"   P2: measured crossing omega_c = {oc:.5f} (log-linear), predicted {2.25 / DMIN:.5f}: "
          f"{'PASS' if abs(oc - 2.25 / DMIN) <= 0.02 else 'FAIL'}; registered 1.4479: {'PASS' if abs(oc - 1.4479) <= 0.02 else 'FAIL'}")
    for om in (F, 1.45, 1.55):                               # grid convergence and saturation in U
        a, _, _ = shell_drops(SLOW, [om], 1e4, 3.0 / 1e4, du=0.002)
        b, _, _ = shell_drops(SLOW, [om], 1e4, 3.0 / 1e4, du=0.001)
        c, _, _ = shell_drops(SLOW, [om], 1e4, 10.0 / 1e4, du=0.002)
        print(f"   check omega = {om:.4f}: du 0.002 -> {a[0]:.6g}, du 0.001 -> {b[0]:.6g}; U = 10 -> {c[0]:.6g}")

def stage_p3():
    print("P3: the f-shell drop at g = 0.3 for lam = 4 and 16, two grids (base: the two slow cells)")
    res = {}
    for lam in (4.0, 16.0):
        for du in (0.002, 0.001):
            dr, _, _ = shell_drops(SLOW, [F], lam, 0.3, du=du)
            res[(lam, du)] = dr[0]
            print(f"   lam = {lam:g}, du = {du}: f-shell drop {dr[0]:.5f} allowances")
    a, b = res[(4.0, 0.001)], res[(16.0, 0.001)]
    print(f"   agreement lam 4 vs 16: {abs(a - b) / max(a, b):.2%} (P3 needs <= 10%); against W(f) = {W_pred(F):.3f}: "
          f"{a / W_pred(F):.3f}, {b / W_pred(F):.3f} (needs within 25%)")
    ok = abs(a - b) / max(a, b) <= 0.10 and abs(a / W_pred(F) - 1) <= 0.25 and abs(b / W_pred(F) - 1) <= 0.25
    print(f"   P3: {'PASS' if ok else 'FAIL'}")
    # the 27 December table's integration, for the record: 61-point trapezoid in y on [0, 0.3]
    yg = np.linspace(0.0, 0.3, 61)
    for lam in (4.0, 16.0):
        d = np.array([X_of(SLOW + [(F, lam)], y) - X_of(SLOW, y) if y > 0 else 0.0 for y in yg])
        print(f"   61-point y grid as in the 27 December table, lam = {lam:g}: {TAU * np.trapz(np.maximum(-d, 0), yg) / UNIT:.3f}")

def first_crossing(us, cum, lam):
    i = np.where(cum >= 1.0)[0]
    if len(i) == 0: return None
    i = int(i[0]); t = (1.0 - cum[i - 1]) / (cum[i] - cum[i - 1])
    return (us[i - 1] + t * (us[i] - us[i - 1])) / lam

def stage_p4():
    print("P4: negative control, lam = Lambda on the cell at f: first coupling g_1 where the f-shell drop reaches one allowance")
    out = {}
    for Lam in (4.0, 16.0, 64.0, 256.0, 1024.0):
        _, us, cum = shell_drops(SLOW, [F], Lam, 1.0 / Lam, du=0.0005)
        g1 = first_crossing(us, cum[0], Lam)
        out[Lam] = Lam * g1
        print(f"   Lambda = {Lam:6g}: g_1 = {g1:.6e}, Lambda g_1 = {Lam * g1:.6f}")
    ref = out[1024.0]
    ok = all(abs(out[L] / ref - 1) <= 0.02 for L in (16.0, 64.0, 256.0)) and abs(out[4.0] / ref - 1) <= 0.10
    print(f"   spread relative to Lambda = 1024: " + ", ".join(f"{L:g}: {out[L] / ref - 1:+.3%}" for L in out))
    print(f"   P4: {'PASS' if ok else 'FAIL'}; u_1 = {ref:.6f}")
    return ref

def stage_p5():
    print("P5: safe cells at any width (the f cell absent)")
    safe = [2.0, 2.5, 3.0, 4.0, 5.0]
    worst = 0.0
    for lam in (1.0, 1e2, 1e4, 1e6):
        dr, _, _ = shell_drops(SLOW, safe, lam, 0.3, du=0.005)
        worst = max(worst, float(np.sum(dr)))
        print(f"   lam = {lam:g} on all five: shell drops " + ", ".join(f"{v:.2e}" for v in dr) + f"; total {np.sum(dr):.2e}")
    ok_a = worst < 1e-6
    w15 = []
    for lam in (1.0, 10.0, 100.0, 1e4):
        dr, _, _ = shell_drops(SLOW, [1.5], lam, 0.3, du=0.002)
        w15.append(dr[0]); print(f"   omega = 1.5 alone, lam = {lam:g}: drop {dr[0]:.5f} allowances (W(1.5) = {W_pred(1.5):.5f})")
    ok_b = max(w15) < 1.0
    print(f"   P5: safe five {'PASS' if ok_a else 'FAIL'} (worst total {worst:.2e}); omega = 1.5 {'PASS' if ok_b else 'FAIL'}")

def stage_p6(u1):
    print(f"P6: bounded dangerous width lam_f = L: drop at g = 0.98 u_1/L must be below one allowance (u_1 = {u1:.6f})")
    ok = True
    for L in (1.0, 4.0, 16.0):
        lo, _, _ = shell_drops(SLOW, [F], L, 0.98 * u1 / L, du=0.0005)
        hi, _, _ = shell_drops(SLOW, [F], L, 1.02 * u1 / L, du=0.0005)
        ok &= lo[0] < 1.0
        print(f"   L = {L:g}: drop at 0.98 u_1/L = {lo[0]:.4f}, at 1.02 u_1/L = {hi[0]:.4f}")
    print(f"   P6: {'PASS' if ok else 'FAIL'}")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    U0, DMIN = delta_min()
    if what in ("inputs", "all"): stage_inputs()
    if what in ("p1", "all"): stage_p1()
    if what in ("p3", "all"): stage_p3()
    u1 = None
    if what in ("p4", "all", "p6"): u1 = stage_p4()
    if what in ("p5", "all"): stage_p5()
    if what in ("p6", "all"): stage_p6(u1)
