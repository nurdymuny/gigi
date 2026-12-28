"""Registered synthetic comparison. Run with Python -B and an isolated GIGI binary."""
import argparse
import csv
import hashlib
import json
import platform
import sys
import tempfile
from math import atan, cos, log, pi, sin, sqrt, tan
from pathlib import Path

import numpy as np
import scipy
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma, roots_legendre

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "e2e" / "probes"))
from conduct_settle_live import Engine
from track_mode_helike import insert

REG = "c2ae48bc31ba2fc6a2e4602ecf4e6d0d55f9b4cf"
RATIOS = (1.5, 2, 3, 4)
LENGTHS = (1, 10, 100, 1000, 10000)
WIDTHS = (10, 100, 1000)
GRIDS = ((-32, 6, 4096), (-36, 7, 8192))
TOL = 1e-8


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path, rows):
    if not rows:
        raise ValueError("empty table: " + path.name)
    with path.open("x", encoding="ascii", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def quadrature(lo, hi, order):
    x, w = roots_legendre(order)
    ends = np.linspace(lo, hi, int(np.ceil(4*(hi-lo))) + 1)
    h = np.diff(ends)[:, None] / 2
    t = (ends[:-1, None] + h*(x+1)).ravel()
    return t, np.exp(t)*(h*w).ravel()


def detect(r, U, order):
    """No predicted locations in the scan. Split the time window at U."""
    a, b = quadrature(-40., 0., order)
    c, d = quadrature(0., log(r), order)
    x = np.r_[a, c] + log(U)
    weights = np.r_[b, -d/(r-1)]
    log_moment = -2/pi * (x @ weights)

    def read(nu, remove=False):
        phase = np.exp(-1j*nu*x)
        if remove:
            return abs(phase[:len(b)] @ b)
        y = weights*phase
        z = y.sum()
        return abs(z), 2*(z.conjugate()*(-1j*(x @ y))).real

    def deriv(nu):
        return read(nu)[1]

    rows = []
    grid = np.arange(10, 1001)/20
    slopes = [deriv(nu) for nu in grid]
    for i in range(1, len(grid)):
        if slopes[i-1] < 0 <= slopes[i]:
            left, right = grid[i-1:i+1]
            nu = brentq(deriv, left, right, xtol=1e-13)
            depth = read(nu)[0]
            rows.append(dict(r=r, U=U, order=order, left=left, right=right,
                             nu=nu, depth=depth, kept=int(depth <= 1e-9),
                             minus=read(nu-.1)[0], plus=read(nu+.1)[0],
                             box=read(nu, remove=True)))
    return rows, log_moment


def run_search(out):
    minima, cells = [], []
    for r in RATIOS:
        for U in LENGTHS[:3]:
            for order in (12, 20):
                rows, dc = detect(r, U, order)
                minima.extend(rows)
                cells.append(dict(r=r, U=U, order=order, dc=dc, minima=len(rows)))
    table(out/"minima.csv", minima)
    table(out/"search.csv", cells)


def score_search(out):
    with (out/"minima.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (out/"search.csv").open() as f:
        cells = list(csv.DictReader(f))
    counts, roots, dc_errors = [], {}, []
    for p in cells:
        r, u, q = float(p["r"]), int(p["U"]), int(p["order"])
        dc_errors.append(abs(float(p["dc"]) - 2*r*log(r)/(pi*(r-1))))
        retained = [x for x in rows if all(x[k] == p[k] for k in ("r", "U", "order"))
                    and int(x["kept"])]
        counts.append(len(retained) == int(50*log(r)/(2*pi)))
        for n, x in enumerate(retained, 1):
            roots[r, u, q, n] = float(x["nu"])
    keys = sorted({(r, n) for r, _, _, n in roots})
    scores = []
    for r, n in keys:
        group = [v for (a, _, _, i), v in roots.items() if (a, i) == (r, n)]
        expected = 2*pi*n/log(r)
        scores.append(dict(r=r, n=n, expected=expected, low=min(group), high=max(group),
                           max_error=max(abs(v-expected) for v in group),
                           spread=max(group)-min(group), observations=len(group)))
    table(out/"zeros.csv", scores)
    valid = [x for x in rows if int(x["kept"])]
    summary = dict(cells=len(cells), counts_ok=all(counts), roots=len(scores),
                   detections=len(valid), rejected=len(rows)-len(valid),
                   max_error=max(x["max_error"] for x in scores),
                   max_spread=max(x["spread"] for x in scores),
                   max_depth=max(float(x["depth"]) for x in valid),
                   min_flank=min(float(x[k]) for x in valid for k in ("minus", "plus")),
                   min_box=min(float(x["box"]) for x in valid), max_dc_error=max(dc_errors))
    summary["passed"] = bool(all(counts) and len(cells) == 24 and
        all(x["observations"] == 6 for x in scores) and
        max(summary["max_error"], summary["max_spread"]) <= TOL and
        summary["min_flank"] > 1e-5 and summary["min_box"] > .01 and
        summary["max_dc_error"] <= 1e-9)
    return summary


def integrate(f, lo, hi):
    return quad(f, lo, hi, epsabs=2e-13, epsrel=2e-13, limit=250)[0]


def memory(T, U=None, r=None):
    # Positive half of -integral a(u) N(u) du doubled, u=T tan(z).
    if U is None:
        return integrate(lambda u: 4*T*u*u/(pi*(u*u+T*T)**2), 0, np.inf)
    cut = atan(U/T)
    inner = integrate(lambda z: 4*sin(z)**2/pi, 0, cut)

    def wing(z):
        a = (r*U - T*tan(z))/(r-1)
        return 4*a*sin(z)*cos(z)/(pi*T)

    return inner + integrate(wing, cut, atan(r*U/T))


def area(T, U, r):
    return 2*(r*atan(U/T)-atan(r*U/T))/(pi*(r-1))


def charge(theta, orientation, electric):
    # Smooth negative cap indicator; its derivative is a unit bump.
    # Move the derivative of the bump onto the tensor before integrating.
    delta = 1e-5

    def bump(x):
        return np.exp(-1/(1-x*x)) if abs(x) < 1 else 0.

    def contraction(x):
        z = theta + x*delta
        h = 1.5*sin(z)**2
        dh = 3*sin(z)*cos(z)
        angular_derivative = np.array([[0., 1.], [1., 0.]])
        pattern = np.diag([1., -1.]) if electric else angular_derivative
        return (bump(x)*np.sum(angular_derivative*pattern)
                * (dh*sin(z) + 2*h*cos(z))/2)

    return (orientation*2*pi*integrate(contraction, -1, 1)
            / (sqrt(48*pi/5)*integrate(bump, -1, 1)))


def angular_controls():
    for theta in (pi/3, pi/2):
        for orientation in (1, -1):
            for electric in (False, True):
                measured = charge(theta, orientation, electric)
                loop = (0 if electric else
                        orientation*12*pi*sin(theta)**2*cos(theta)/sqrt(48*pi/5))
                yield dict(theta=theta, orientation=orientation, electric=int(electric),
                           charge=measured, loop=loop, error=abs(measured-loop))


def spectrum(T, grid):
    lo, hi, count = grid
    dx = (hi-lo)/count
    x = lo + dx*np.arange(count)
    w = np.exp(x)
    nu = 2*pi*np.fft.fftfreq(count, d=dx)
    factor = count*dx*np.exp(1j*nu*lo)
    a = np.exp(-w)
    broad = np.exp(-T*w)
    signals = [a, broad, -a*np.expm1(-(T-1)*w)]
    spectra = [factor*np.fft.ifft(w*f) for f in signals]
    delta = 1+1j*nu
    first = gamma(delta)
    second = first*np.exp(-delta*log(T))
    error = max(np.max(abs(u-v)) for u, v in zip(spectra, [first, second, first-second]))
    # Real chart, unitary measure dnu/(2 pi). Keep both quadratures.
    matrix = np.column_stack([np.r_[f.real, f.imag] for f in spectra])/sqrt(count*dx)
    gram = matrix.T @ matrix
    a, h, d = .25, 1/(1+T)**2, .25/T**2
    exact = np.array([[a,h,a-h], [h,d,h-d], [a-h,h-d,a+d-2*h]])
    return matrix[:, 0], matrix[:, 2], error, np.max(abs(gram-exact))


def sines(x, y):
    p, q = (np.linalg.qr(z, mode="reduced")[0] for z in (x, y))
    return np.linalg.svd(p-q@(q.T@p), compute_uv=False)[::-1]


def oracle(T, A, B):
    # Augmented Gram determinant for the non-common column.
    a, h, d = .25, 1/(1+T)**2, .25/T**2
    aa, bb, ab = a+A*A, a+d-2*h+B*B, a-h+A*B
    return sqrt(max(0., 1-ab*ab/(aa*bb)))


def native(engine, index, left, right):
    names = [f"plane{index}{side}" for side in ("a", "b")]
    for name, frame in zip(names, (left, right)):
        q = np.linalg.qr(frame, mode="reduced")[0]
        p = q @ q.T
        insert(engine, name, 2*np.eye(4)-(p+p.T)/2)
    query = (f"TRACK_MODE {names[0]} TO {names[1]} ON h METRIC mass "
             "CHART radiation OPERATOR complement FROM_RANK 0 COUNT 2 "
             "GAP 0.000001 MAX_SIN 0.9999;")
    result = engine.ok("/v1/gql", dict(query=query))
    head, *items = result["rows"]
    candidate = next(i for i in items if i["kind"] == "candidate" and i["start_rank"] == 0)
    if (head["status"] != "matched" or head.get("target_start_rank") != 0
            or not candidate["selected"] or candidate["end_rank_exclusive"] != 2):
        raise ValueError("no rank-zero match: "+str(head["status"]))
    return np.array(candidate["principal_sines"]), max(head[k] for k in (
        "left_residual", "right_residual", "left_orthogonality", "right_orthogonality"))


def comparisons(engine, out):
    angular = list(angular_controls())
    table(out/"angular.csv", angular)
    moments = {t: memory(t) for t in (1, *WIDTHS)}
    cases, scans = [], []
    for T in WIDTHS:
        for r in RATIOS:
            for U in LENGTHS:
                A, wide = memory(1, U, r), memory(T, U, r)
                B = A-wide
                p, q = area(1, U, r), area(T, U, r)
                cases.append(dict(T=T, r=r, U=U, A=A, B=B, broad=wide,
                                  broad_raw=2*atan(U/T)/pi, direct_A=p, direct_B=p-q,
                                  error=max(abs(A-p),abs(q-wide),abs(B-(p-q)))))
    table(out/"windows.csv", cases)

    def records(T):
        yield "raw", 0, 0, 0., 0., 0., 0.
        yield "full", 0, 0, moments[1], moments[1]-moments[T], 1., 0.
        for case in cases:
            if case["T"] == T:
                yield ("finite", case["r"], case["U"], case["A"], case["B"],
                       case["direct_A"], case["direct_B"])

    turn = np.array([[cos(.37),-sin(.37)], [sin(.37),cos(.37)]])
    for grid in GRIDS:
        for T in WIDTHS:
            f, g, fft_err, gram_err = spectrum(T, grid)
            z = np.zeros_like(f)
            first = np.column_stack([np.r_[f,z], np.r_[z,f]])
            second = np.column_stack([np.r_[f,z], np.r_[z,g]])
            raw = sines(first, second)
            # Compress by isometry on the magnetic span, not by fitted angles.
            unit = f/np.linalg.norm(f)
            residual = g - unit*(unit@g)
            coordinates = np.column_stack([unit, residual/np.linalg.norm(residual)])
            plane = np.eye(4)[:, :2]
            other = plane.copy()
            other[1:3,1] = coordinates.T@g/np.linalg.norm(g)
            for mode, r, U, A, B, p, q in records(T):
                left, right = plane.copy(), other.copy()
                left[3,1], right[3,1] = A/np.linalg.norm(f), B/np.linalg.norm(g)
                # RX* and its independent change-of-basis check in the radiation chart.
                responses, rotation = [], []
                for mat in (left, right):
                    X, R = mat[:3], mat[3]
                    op = R@X.T
                    responses.append(op)
                    rotation.append(np.linalg.norm(op - (R@turn)@(X@turn).T))
                opdiff = np.linalg.norm(responses[0]-responses[1])
                removed = sines(left[:3], right[:3])
                js = sines(left, right)
                ns, diagnostics = native(engine, len(scans), left, right)
                expected = oracle(T,p,q)
                error = max(fft_err,gram_err,*rotation,diagnostics,max(abs(raw-removed)),
                            abs(raw[0]),abs(raw[1]-oracle(T,0.,0.)),abs(js[0]),
                            abs(js[-1]-expected),max(abs(js-ns)),
                            abs(opdiff-2) if mode=="full" else 0.)
                scans.append(dict(N=grid[-1],T=T,mode=mode,r=r,U=U,area_A=A,area_B=B,
                                  raw_sine=raw[-1],removed=removed[-1],operator=opdiff,
                                  lifted=js[-1],native_low=ns[0],native_high=ns[-1],
                                  expected=expected,fft_error=fft_err,gram_error=gram_err,
                                  rotation_error=max(rotation),engine_error=diagnostics,error=error))
    table(out/"planes.csv", scans)
    checks = dict(angular_error=max(i["error"] for i in angular),
                  area_error=max(i["error"] for i in cases),
                  all_time_error=max(abs(x-1) for x in moments.values()),
                  plane_error=max(i["error"] for i in scans))
    monotone = True
    for grid in GRIDS:
        rows = [i for i in scans if i["N"] == grid[-1] and i["mode"] == "full"]
        monotone &= bool(len(rows)==3 and all(np.diff([i["raw_sine"] for i in rows]) < 0)
                         and rows[-1]["raw_sine"] < .002 and rows[-1]["native_high"] > .89)
    small = [i for i in cases if i["T"] == 100 and i["U"] == 1]
    suppressed = len(small) == 4 and all(abs(i["broad"]) < i["broad_raw"] for i in small)
    return dict(errors=checks, raw_decreases_and_endpoint=monotone, suppression=suppressed,
                moments=moments, native_matches=len(scans), windows=len(cases),
                passed=bool(monotone and suppressed and len(scans)==132 and len(cases)==60
                            and max(checks.values()) <= TOL))


def save(path, obj):
    payload = json.dumps(obj, indent=2, allow_nan=False)
    with path.open("x", encoding="ascii", newline="\n") as f:
        f.write(payload+"\n")
    print(payload)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["search", "score", "track"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    out = args.output
    meta = dict(registration=REG, source_sha256=sha(Path(__file__)),
                python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                os=platform.system(), machine=platform.machine())
    if args.stage == "search":
        out.mkdir(parents=True, exist_ok=False)
        run_search(out)
        save(out/"before-scoring.json", dict(**meta, minima_sha256=sha(out/"minima.csv"),
                                            search_sha256=sha(out/"search.csv")))
    elif args.stage == "score":
        freeze = json.loads((out/"before-scoring.json").read_text())
        for name in ("minima", "search"):
            if freeze[name+"_sha256"] != sha(out/(name+".csv")):
                raise ValueError("candidate record changed")
        save(out/"A.json", dict(**meta, search=score_search(out)))
    else:
        if args.binary is None or not args.binary.is_file():
            parser.error("track needs --binary PATH")
        with tempfile.TemporaryDirectory(prefix="celestial-") as temp:
            with Engine(args.binary, Path(temp)) as engine:
                measurements = comparisons(engine, out)
            save(out/"B.json", dict(**meta, engine_sha256=sha(args.binary),
                                    tracking=measurements))


if __name__ == "__main__":
    main()
