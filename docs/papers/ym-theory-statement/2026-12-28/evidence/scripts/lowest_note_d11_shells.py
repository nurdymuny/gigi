"""Shell increments of the D.11 integrated covariance in the cell family (D.38) of The Lowest Note.

H(y) = sum_k omega_k L_k(lambda_k y), L(u) = u^2 T + u^-2 W (one plaquette per cell, normalized so the free cell frequency is
1), cells meeting at the root (one global colour singlet). Adding cells in order of frequency plays the role of adding
shells. With s = tau (the explicit time 40 log 2 for lowest free frequency v = 1),
    X_m(y) = <dH/dy>_tau - <dH/dy>_2tau   (cells 1..m),       Delta X_m = X_{m+1} - X_m,
and by the fundamental theorem of calculus in y, the shell increment of the log ratio is
    Delta F_m(g) = Delta F_m(0) - tau int_0^g Delta X_m(y) dy,
so only the negative parts of Delta X_m can raise the ratio. Free comparison: lambda = 0 gives X = 0.
Usage: python3 -I lowest_note_d11_shells.py
"""
import sys, math
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lowest_note_d11_lattice import cell_sector

TAU = 40 * math.log(2)

def cell_levels(u, Lmax=4, nlev=6):
    """Normalized cell (frequency 1): levels relative to the cell ground, slopes d/du, conjugation spin L."""
    out = []; E0 = S0 = None
    for L in range(Lmax + 1):
        w, s = cell_sector(2 * u, L, nlev=nlev)        # cell_sector uses z = 2u with a = 1, b = 2 (unit frequency)
        s = 2 * s                                      # d/du = 2 d/dz
        if L == 0: E0, S0 = w[0], s[0]
        out += [(w[k] - E0, s[k] - S0, L) for k in range(len(w))]
    return out

def X_of(cells, y, ecut=5.0):
    """Integrated covariance at s = tau for the singlet spectrum of the given cells [(omega, lambda), ...]."""
    states = {(0.0, 0.0, 0): 1.0}
    for om, lam in cells:
        lv = [(om * e, om * lam * sl, L) for (e, sl, L) in cell_levels(lam * y) if om * e <= ecut]
        new = {}
        for (e, s, S), mlt in states.items():
            for (ec, sc, L) in lv:
                if e + ec > ecut: continue
                for S2 in range(abs(S - L), S + L + 1):
                    key = (round(e + ec, 10), round(s + sc, 10), S2)
                    new[key] = new.get(key, 0.0) + mlt
        states = new
    sing = [(e, s, m) for (e, s, S), m in states.items() if S == 0]
    e = np.array([x[0] for x in sing]); sl = np.array([x[1] for x in sing]); m = np.array([x[2] for x in sing])
    def avg(t):
        w = m * np.exp(-t * e); return np.sum(w * sl) / np.sum(w)
    return avg(TAU) - avg(2 * TAU)

def run(label, cells, ys):
    print(f"{label}: cells (omega, lambda) = {cells}")
    for y in ys:
        Xs = [X_of(cells[:k], y) for k in range(2, len(cells) + 1)]          # start from the two slow cells
        inc = np.diff(Xs)
        print(f"   y={y:<5g} X(two slow cells) = {Xs[0]:+.3e}; shell increments " + ", ".join(f"{d:+.1e}" for d in inc))
    # integral over y of the negative parts, shell by shell (trapezoid on a fine grid)
    yg = np.linspace(0.0, max(ys), 61); neg = []
    for k in range(2, len(cells)):
        d = np.array([X_of(cells[:k + 1], y) - X_of(cells[:k], y) if y > 0 else 0.0 for y in yg])
        neg.append(TAU * np.trapz(np.maximum(-d, 0.0), yg))
    print(f"   tau * int_0^{max(ys):g} [Delta X_m]_- dy per shell: " + ", ".join(f"{v:.2e}" for v in neg))
    unit = 2.0 ** -90                                                          # a*/4 at the explicit time (D.8)
    print(f"   the same in units of the whole (D.13) allowance a*/4 = 2^-90: " + ", ".join(f"{v / unit:.2g}" for v in neg))

if __name__ == "__main__":
    slow = [(1.0, 1.0), (1.0, 1.0)]
    fast = [(1.5, 1.0), (2.0, 1.0), (2.5, 1.0), (3.0, 1.0), (4.0, 1.0), (5.0, 1.0)]
    f = (math.sqrt(33) - 3) / 2
    ys = (0.05, 0.1, 0.2, 0.3)
    run("all lambda = 1 (D.14/D.15 regime)", slow + [(f, 1.0)] + fast, ys)
    for lam in (4.0, 16.0):
        run(f"drifting width lambda = {lam:g} on the cell at f = {f:.4f} (D.16 mechanism)", slow + [(f, lam)] + fast, ys)
