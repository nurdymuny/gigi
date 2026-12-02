"""Roll of a handle carried without spinning about its own axis (parallel transport on the sphere of directions).

The handle direction n(s) traces a closed loop on the unit sphere. A mark e on the handle, perpendicular to n,
is carried with no spin about n: de/ds = -(e . dn/ds) n. After the loop, e comes back rotated about n by the
holonomy angle. Prediction (Gauss-Bonnet): the angle equals the signed solid angle enclosed, mod 2 pi.
Cases: cones of tilt 30, 45, 60 degrees; a figure eight with equal lobes of opposite sense; a back-and-forth arc.
Writes transport.json; exits 1 if a case misses its prediction by more than 1e-6 rad.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

N = 200000


def transport(path):
    n = path / np.linalg.norm(path, axis=1)[:, None]
    e = np.cross(n[0], [1.0, 0.0, 0.0] if abs(n[0][0]) < 0.9 else [0.0, 1.0, 0.0])
    e /= np.linalg.norm(e)
    e0 = e.copy()
    for k in range(len(n) - 1):
        # exact minimal rotation taking n[k] to n[k+1], applied to e
        a, b = n[k], n[k + 1]
        v, c = np.cross(a, b), float(a @ b)
        s = np.linalg.norm(v)
        if s > 0:
            ax = v / s
            ang = math.atan2(s, c)
            e = e * math.cos(ang) + np.cross(ax, e) * math.sin(ang) + ax * (ax @ e) * (1 - math.cos(ang))
        e -= (e @ b) * b
        e /= np.linalg.norm(e)
    nn = n[-1]
    ang = math.atan2(float(nn @ np.cross(e0, e)), float(e0 @ e))
    return ang


def cone(tilt, turns=1, sense=1):
    t = np.linspace(0, 2 * math.pi * turns, N + 1)
    return np.column_stack([math.sin(tilt) * np.cos(sense * t), math.sin(tilt) * np.sin(sense * t),
                            math.cos(tilt) * np.ones_like(t)])


def wrap(x):
    return (x + math.pi) % (2 * math.pi) - math.pi


def main():
    rows = []
    for deg in (30, 45, 60):
        tl = math.radians(deg)
        pred = 2 * math.pi * (1 - math.cos(tl))
        rows.append(dict(case=f"cone {deg} deg, one turn", holonomy=transport(cone(tl)), predicted=wrap(pred)))
        rows.append(dict(case=f"cone {deg} deg, two turns", holonomy=transport(cone(tl, 2)), predicted=wrap(2 * pred)))
    # figure eight: two equal lobes, opposite sense, joined at the base direction (tilt 45 deg about x)
    tl, r = math.radians(45), math.radians(15)
    t = np.linspace(0, 2 * math.pi, N + 1)
    def lobe(sign):
        # small circle of angular radius r centered on a direction tilted by +-r from the base direction
        cdir = np.array([math.sin(tl) * math.cos(sign * r), math.sin(tl) * math.sin(sign * r), math.cos(tl)])
        cdir /= np.linalg.norm(cdir)
        base = np.array([math.sin(tl), 0, math.cos(tl)])
        u = base - (base @ cdir) * cdir; u /= np.linalg.norm(u)
        w = np.cross(cdir, u)
        rr = math.acos(base @ cdir)
        return np.cos(rr) * cdir + np.sin(rr) * (np.cos(sign * t)[:, None] * u + np.sin(sign * t)[:, None] * w)
    eight = np.vstack([lobe(+1), lobe(-1)[1:]])
    rows.append(dict(case="figure eight, equal lobes of opposite sense", holonomy=transport(eight), predicted=0.0))
    lb = lobe(+1)
    centre = np.array([math.sin(tl) * math.cos(r), math.sin(tl) * math.sin(r), math.cos(tl)])
    centre /= np.linalg.norm(centre)
    radius = math.acos(float(np.array([math.sin(tl), 0, math.cos(tl)]) @ centre))
    rows.append(dict(case="one lobe alone", holonomy=transport(lb), predicted=wrap(2 * math.pi * (1 - math.cos(radius)))))
    arc = np.linspace(-1, 1, N // 2 + 1)
    back = np.concatenate([arc, arc[::-1][1:]])
    stroke = np.column_stack([np.sin(math.radians(45)) * np.cos(0.6 * back), np.sin(math.radians(45)) * np.sin(0.6 * back),
                              np.full_like(back, math.cos(math.radians(45)))])
    rows.append(dict(case="back-and-forth arc", holonomy=transport(stroke), predicted=0.0))
    ok = True
    for r_ in rows:
        r_["error"] = abs(wrap(r_["holonomy"] - r_["predicted"]))
        r_["holonomy_deg"] = math.degrees(r_["holonomy"])
        ok &= r_["error"] < 1e-6
        print(f"{r_['case']:45s} holonomy {r_['holonomy_deg']:9.4f} deg  predicted {math.degrees(r_['predicted']):9.4f}  error {r_['error']:.1e}")
    Path(__file__).with_name("transport.json").write_text(json.dumps(dict(rows=rows, passed=ok), indent=2) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
