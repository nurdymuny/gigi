"""Analysis for the registered mop gyroscope test (docs/research/mop-gyroscope-prereg-2026-12-02.md).

Input: one CSV per condition with columns  t (s), wx, wy, wz (rad/s, phone frame, raw gyroscope), and optionally
qw, qx, qy, qz (the phone's fused orientation, phone -> world). The phone's long axis (+y) lies along the handle,
pointing from the head toward the hands.

For each stroke (segmented by the handle direction's azimuth about the vertical completing one turn, or, for back-
and-forth and figure-eight strokes, by returning within CLOSE_DEG of the stroke's start direction), report:
  omega  signed solid angle enclosed by the handle direction n (spherical polygon area, from integrated attitude)
  spin   the dynamic part, integral of (w . e_y) dt, the angular velocity about the handle
  roll   the total rotation of the phone frame about the handle from stroke start to end
  identity_error  roll - (omega + spin), wrapped; a data-quality control
usage: python analyze_gyro.py CONDITION.csv [--self-test]
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

CLOSE_DEG = 5.0
EY = np.array([0.0, 1.0, 0.0])


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def qmul(a, b):
    w1, x1, y1, z1 = a; w2, x2, y2, z2 = b
    return np.array([w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2])


def qrot(q, v):
    return qmul(qmul(q, np.r_[0.0, v]), q * np.array([1, -1, -1, -1]))[1:]


def integrate(t, w, q0):
    """Attitude by exact per-sample rotation with the mean of adjacent rates (phone-frame rates, right-multiplied)."""
    qs = [q0 / np.linalg.norm(q0)]
    for k in range(len(t) - 1):
        wm = 0.5 * (w[k] + w[k + 1]); dt = t[k + 1] - t[k]
        a = np.linalg.norm(wm) * dt
        dq = np.r_[1.0, 0, 0, 0] if a == 0 else np.r_[math.cos(a / 2), math.sin(a / 2) * wm / np.linalg.norm(wm)]
        q = qmul(qs[-1], dq)
        qs.append(q / np.linalg.norm(q))
    return np.array(qs)


def solid_angle(ns):
    """Signed solid angle of the closed spherical path ns (closed by the chord back to the start), seen from +n
    side: sum of signed triangle areas from the path's mean direction (Van Oosterom-Strackee)."""
    c = ns.mean(axis=0); c /= np.linalg.norm(c)
    tot = 0.0
    loop = np.vstack([ns, ns[:1]])
    for a, b in zip(loop[:-1], loop[1:]):
        num = c @ np.cross(a, b)
        den = 1 + c @ a + c @ b + a @ b
        tot += 2 * math.atan2(num, den)
    return tot


def stroke_analysis(t, w, qs, i0, i1):
    ns = np.array([qrot(q, EY) for q in qs[i0:i1 + 1]])
    omega = solid_angle(ns)
    spin = float(np.trapezoid(w[i0:i1 + 1] @ EY, t[i0:i1 + 1]))
    # total roll: rotation of the phone frame about the handle between start and end (after removing the small
    # closure mismatch of n by the minimal rotation taking n_end back to n_start)
    q_rel = qmul(qs[i0] * np.array([1, -1, -1, -1]), qs[i1])          # start-frame -> end-frame, in start coords
    n_end_local = qrot(q_rel, EY)
    v = np.cross(n_end_local, EY); s = np.linalg.norm(v); c = float(n_end_local @ EY)
    if s > 1e-12:
        ax = v / s; ang = math.atan2(s, c)
        fix = np.r_[math.cos(ang / 2), math.sin(ang / 2) * ax]
        q_rel = qmul(fix, q_rel)
    roll = 2 * math.atan2(q_rel[2], q_rel[0])                         # rotation about +y
    closure = math.degrees(math.acos(max(-1.0, min(1.0, c))))
    return dict(omega_deg=math.degrees(omega), spin_deg=math.degrees(spin), roll_deg=math.degrees(wrap(roll)),
                identity_error_deg=math.degrees(abs(wrap(roll - omega - spin))), closure_deg=closure,
                duration_s=float(t[i1] - t[i0]))


def segment(t, qs):
    """Strokes = consecutive returns of the handle direction to within CLOSE_DEG of a running anchor, after first
    leaving it by more than 4*CLOSE_DEG."""
    ns = np.array([qrot(q, EY) for q in qs])
    cuts, anchor, left = [0], 0, False
    for k in range(1, len(ns)):
        ang = math.degrees(math.acos(max(-1.0, min(1.0, float(ns[anchor] @ ns[k])))))
        if ang > 4 * CLOSE_DEG:
            left = True
        elif left and ang < CLOSE_DEG:
            j = k
            while j + 1 < len(ns) and ns[anchor] @ ns[j + 1] > ns[anchor] @ ns[j]:
                j += 1
            cuts.append(j); anchor, left = j, False
    return list(zip(cuts[:-1], cuts[1:]))


def load(path):
    rows = list(csv.DictReader(open(path)))
    t = np.array([float(r["t"]) for r in rows]); t -= t[0]
    w = np.array([[float(r["wx"]), float(r["wy"]), float(r["wz"])] for r in rows])
    q = None
    if rows and all(k in rows[0] for k in ("qw", "qx", "qy", "qz")):
        q = np.array([[float(r[k]) for k in ("qw", "qx", "qy", "qz")] for r in rows])
    return t, w, q


def analyze(t, w, qf):
    q0 = qf[0] if qf is not None else np.r_[1.0, 0, 0, 0]
    qs = integrate(t, w, q0)
    strokes = [stroke_analysis(t, w, qs, a, b) for a, b in segment(t, qs)]
    out = dict(samples=len(t), duration_s=float(t[-1]), strokes=strokes)
    if qf is not None:   # independent attitude from the phone's fusion, for the integration check
        drift = [math.degrees(2 * math.acos(min(1.0, abs(float(qa @ qb))))) for qa, qb in zip(qs[::50], qf[::50])]
        out["integration_vs_fused_max_deg"] = max(drift)
    return out


def synthetic(tilt_deg, spin_rate, turns=3, rate=100.0, period=2.0):
    """Exact cone motion: handle (phone +y) tilted tilt_deg from vertical, carried once per period around vertical
    with no spin about itself, plus a constant extra spin. q(t) = Rz(W t) q0 Ry((s - W cos(tilt)) t)."""
    tl = math.radians(tilt_deg); W = 2 * math.pi / period
    t = np.arange(0, turns * period + 1e-9, 1 / rate)
    q0 = np.r_[math.cos((math.pi / 2 - tl) / 2), math.sin((math.pi / 2 - tl) / 2), 0, 0]   # +y raised toward +z
    n0 = qrot(q0, EY)
    cos_t = float(n0[2])
    def rot(axis, ang):
        return np.r_[math.cos(ang / 2), math.sin(ang / 2) * np.asarray(axis, float)]
    qs, ws = [], []
    for tk in t:
        q = qmul(qmul(rot([0, 0, 1], W * tk), q0), rot(EY, (spin_rate - W * cos_t) * tk))
        qs.append(q)
        n = qrot(q, EY)
        w_world = np.array([0, 0, W]) + (spin_rate - W * cos_t) * n
        ws.append(qrot(q * np.array([1, -1, -1, -1]), w_world))
    return t, np.array(ws), np.array(qs)


def self_test():
    ok = True
    for tilt, spin in ((30, 0.0), (60, 0.0), (45, -1.0)):
        t, w, q = synthetic(tilt, spin)
        res = analyze(t, w, q)
        n_dir = qrot(q[0], EY)
        cone = math.degrees(math.acos(n_dir[2]))
        pred = math.degrees(wrap(2 * math.pi * (1 - math.cos(math.radians(cone)))))
        for s in res["strokes"]:
            print(f"tilt {cone:5.1f} spin {spin:+.1f}: omega {s['omega_deg']:8.3f} (cap {pred:8.3f})  spin {s['spin_deg']:9.3f}"
                  f"  roll {s['roll_deg']:8.3f}  identity {s['identity_error_deg']:.2e}  closure {s['closure_deg']:.2f}")
            ok &= s["identity_error_deg"] < 0.5 and abs(wrap(math.radians(s["omega_deg"] - pred))) < math.radians(0.5)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(0 if self_test() else 1)
    t, w, q = load(a.csv)
    res = analyze(t, w, q)
    Path(a.csv).with_suffix(".strokes.json").write_text(json.dumps(res, indent=2) + "\n")
    for s in res["strokes"]:
        print(s)


if __name__ == "__main__":
    main()
