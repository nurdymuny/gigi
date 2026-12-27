"""Driver for lowest_note_berger_tower_ray.block: D(t) at complex t from the zero-regulator block series, in parallel.

Usage:  python3 -I lowest_note_berger_tower_ray_driver.py validate COEFFICIENTS.txt
        python3 -I lowest_note_berger_tower_ray_driver.py ray OUT.json R1,R2,...     (eta = r exp(2 pi i/3), t = 1/eta)
beta_0 and the tail come from fits of B_N over N in [Na, Nmax] with powers N^-4, N^-6, N^-8 (beta_2(t,0) = 0 enforced);
d_z beta_2 from d_z B_N with powers N^0, N^-2, N^-4, N^-6, N^-8. Two windows are reported; their difference is the
stated uncertainty. The head sum runs to Na, the tail is summed from the fitted powers."""
import os, sys, json, math, cmath
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mpmath as mp
import lowest_note_berger_tower_ray as ry

def _work(args):
    t, Ns = args
    out = []
    for N in Ns:
        b = ry.block((N - 1) / 2, t); out.append((N, b["E"], b["Z"]))
    return out

def blocks(t, Ns, pool):
    parts = [Ns[i::24] for i in range(24)]
    rows = sorted((x for r in pool.map(_work, [(t, p) for p in parts if p]) for x in r), key=lambda q: q[0])
    N = np.array([r[0] for r in rows], float); G = np.array([r[1] for r in rows]); Gz = np.array([r[2] for r in rows])
    return N, G / N, (Gz + 2 * np.log(N) * G) / N

def hz(p, n0):
    """sum_{N > n0} N^-p"""
    return float(mp.zeta(p, n0 + 1))

def D_series(t, pool, scale=None):
    a = abs(t); Na = int(max(300, 12 * a)); Nmax = int(max(1500, 40 * a))
    head = list(range(2, Na + 1)); fitN = sorted(set(np.unique(np.geomspace(Na, Nmax, 60).astype(int)).tolist()))
    Nh, Bh, _ = blocks(t, head, pool); Nf, Bf, Bzf = blocks(t, fitN, pool)
    res = []
    for lo in (Na, int(1.5 * Na)):
        sel = Nf >= lo; n = Nf[sel]
        X = np.vstack([n ** 0, n ** -4.0, n ** -6.0, n ** -8.0]).T; cB = np.linalg.lstsq(X, Bf[sel], rcond=None)[0]
        Xz = np.vstack([n ** 0, n ** -2.0, n ** -4.0, n ** -6.0, n ** -8.0]).T; cz = np.linalg.lstsq(Xz, Bzf[sel], rcond=None)[0]
        b0, db2 = cB[0], cz[1]
        tail = cB[1] * hz(3, Na) + cB[2] * hz(5, Na) + cB[3] * hz(7, Na)
        D = -13 / 12 * b0 + 0.5 * db2 + np.sum(Nh * (Bh - b0)) + tail
        res.append((D, b0, db2))
    return res[0][0], abs(res[0][0] - res[1][0]), res[0]

def series_D(t, path):
    lo, hi = [], []
    for line in open(path):
        if line.startswith("n = "):
            x_, y_ = line.split("c [")[1].split("]")[0].split(","); lo.append(float(x_)); hi.append(float(y_))
    c = [(x + y) / 2 for x, y in zip(lo, hi)]; s = (t - 1) / (t + 1)
    return sum(ck * s ** (k + 1) for k, ck in enumerate(c)), abs(s)

if __name__ == "__main__":
    with Pool(12) as pool:
        if sys.argv[1] == "validate":
            print("against the certified 36-term s-series (its own truncation is about 4 |s|^37):")
            for t in (3.0, 2 * cmath.exp(-0.25j * math.pi), 3 * cmath.exp(-0.3j * math.pi), 1.5 * cmath.exp(0.4j * math.pi)):
                D, err, (D0, b0, db2) = D_series(complex(t), pool); Ds, sabs = series_D(complex(t), sys.argv[2])
                print(f"   t = {complex(t):.4f}: block series D = {D:.9f} (window spread {err:.1e});  36-term s-series = {Ds:.9f} (|s| = {sabs:.3f});  diff {abs(D - Ds):.1e}")
            print("against the deep tower readings on the real axis:")
            for t, ref in ((10.0, -5.072787), (30.0, -25.713638), (100.0, -157.960356)):
                D, err, _ = D_series(complex(t), pool)
                print(f"   t = {t:g}: block series D = {D.real:+.6f} (window spread {err:.1e});  deep tower {ref:+.6f};  diff {abs(D.real - ref):.1e}")
        elif sys.argv[1] == "ray":
            om = cmath.exp(2j * math.pi / 3); K = 0.15963074482; rows = []
            for r in map(float, sys.argv[3].split(",")):
                eta = om * r; t = 1 / eta
                D, err, (D0, b0, db2) = D_series(t, pool)
                Y = K + eta ** 1.5 * D
                rows.append({"r": r, "t": [t.real, t.imag], "D": [D.real, D.imag], "D_spread": err, "Y": [Y.real, Y.imag], "absY": abs(Y), "absY_err": err * r ** 1.5})
                print(f"r = {r:<7g} |t| = {abs(t):8.2f}: D = {D:.6f} (+- {err:.1e});  Y = {Y:.6e};  |Y| = {abs(Y):.4e} (+- {err * r ** 1.5:.1e})", flush=True)
                json.dump(rows, open(sys.argv[2], "w"), indent=1)
