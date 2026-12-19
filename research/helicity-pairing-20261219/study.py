"""Registered real Abelian cubic cochain comparison, integer + fixed smooth fields."""
from collections import defaultdict
from itertools import product
from math import cos, fsum, pi, sin
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
REGISTRATION = "4ac7035108c7bb9d222bb2f2a043bb502f09f3b0"
SOURCE = "ff87d8e484c922050f43a896e669f83d010c9db4"


def sites(l):
    return list(product(range(l), repeat=3))


def shift(s, axis, l, amount=1):
    out = list(s)
    out[axis] = (out[axis] + amount) % l
    return tuple(out)


def key(s, i):
    return (*s, i)


def gradient(phi, l):
    return {key(s, i): phi[shift(s, i, l)] - phi[s]
            for s in sites(l) for i in range(3)}


def curl(a, l):
    faces = {}
    for s in sites(l):
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            faces[key(s, i)] = (a[key(s, j)] + a[key(shift(s, j, l), k)]
                                - a[key(shift(s, k, l), j)] - a[key(s, k)])
    return faces


def pair(a, faces, l, mode, exact):
    terms = (a[key(s, i)] * faces[key(shift(s, i, l, mode), i)]
             for s in sites(l) for i in range(3))
    return sum(terms) if exact else fsum(terms)


def add(a, b):
    return {k: x + b[k] for k, x in a.items()}


def all_pairs(a, faces, l, exact):
    return {name: pair(a, faces, l, direction, exact)
            for name, direction in (("original", 0), ("shifted", 1), ("backward", -1))}


def sparse_add(out, k, v):
    out[k] += v
    if not out[k]:
        del out[k]


def incidence(l):
    """Independent directed edge lists and closed oriented face paths."""
    vs = sites(l)
    # Represent each edge as the ordered pair of its actual vertices, not a
    # derivative stencil. L>=3 ensures opposite directions are distinct.
    edges = [(s, shift(s, i, l)) for s in vs for i in range(3)]
    edge_id = {e: n for n, e in enumerate(edges)}
    g = [{u: -1, v: 1} for u, v in edges]
    c = []
    for s in vs:
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            vj, vk = shift(s, j, l), shift(s, k, l)
            vjk = shift(vj, k, l)
            path = [s, vj, vjk, vk, s]
            row = defaultdict(int)
            for u, v in zip(path, path[1:]):
                if (u, v) in edge_id:
                    sparse_add(row, edge_id[(u, v)], 1)
                else:
                    sparse_add(row, edge_id[(v, u)], -1)
            c.append(dict(row))
    return vs, edges, g, c


def apply(rows, vector):
    return [sum(v * vector[k] for k, v in row.items()) for row in rows]


def face_assignment(vs, l, mode):
    labels = {key(s, i): 3 * n + i for n, s in enumerate(vs) for i in range(3)}
    return [labels[key(shift(s, i, l, mode), i)] for s in vs for i in range(3)]


def matrix_audit(l):
    vs, edges, g, c = incidence(l)
    cg = defaultdict(int)
    for f, row in enumerate(c):
        for e, sign in row.items():
            for v, d in g[e].items():
                sparse_add(cg, (f, v), sign * d)
    products = {}
    for mode in (0, 1, -1):
        p = face_assignment(vs, l, mode)
        result = defaultdict(int)
        for e, edge_row in enumerate(g):
            for v, d in edge_row.items():
                for e2, sign in c[p[e]].items():
                    sparse_add(result, (v, e2), d * sign)
        products[str(mode)] = len(result)
    return {"L": l, "vertices": len(vs), "edges": len(edges), "faces": len(c),
            "CG_nonzero": len(cg), "GTPC_nonzero": products,
            "pass": len(cg) == 0 and products["1"] == 0 and products["0"] > 0 and products["-1"] > 0}


def integer_fixture(l, planted=False):
    a, phi = {}, {}
    for s in sites(l):
        i, j, k = s
        if planted:
            vec = (0, 0, int(s == (0, 0, 0)))
            phi[s] = int(s == (1, 0, 0))
        else:
            vec = ((3*i+5*j*k+2*k*k+1) % 11 - 5,
                   (2*j+3*i*k+i*i+4) % 13 - 6,
                   (5*k+2*i*j+3*j*j+2) % 17 - 8)
            phi[s] = (i*j+2*j*k+3*k*i+i*i+2) % 13 - 6
        for axis, x in enumerate(vec):
            a[key(s, axis)] = x
    return a, phi


def integer_compare(l, planted=False):
    vs, _, g, c = incidence(l)
    labels = [key(s, i) for s in vs for i in range(3)]
    a, phi = integer_fixture(l, planted)
    d = gradient(phi, l)
    aa = add(a, d)
    independent_d = apply(g, phi)
    checks = [independent_d == [d[k] for k in labels]]
    result = {"L": l, "name": "planted" if planted else "dense-integer"}
    initial_faces = curl(a, l)
    for name, field in (("base", a), ("gauge", aa)):
        faces = curl(field, l)
        vector = [field[k] for k in labels]
        matrix_faces = apply(c, vector)
        checks.append(matrix_faces == [faces[k] for k in labels] and faces == initial_faces)
        direct = all_pairs(field, faces, l, True)
        for mode, label in ((0,"original"), (1,"shifted"), (-1,"backward")):
            p = face_assignment(vs, l, mode)
            independent = sum(x * matrix_faces[j] for x, j in zip(vector, p))
            checks.append(independent == direct[label])
        result[name] = direct
    result["changes"] = {k: result["gauge"][k] - result["base"][k] for k in result["base"]}
    result["negative_field_shifted"] = pair({k:-v for k,v in a.items()}, {k:-v for k,v in initial_faces.items()}, l, 1, True)
    checks.append(result["negative_field_shifted"] == result["base"]["shifted"])
    checks.append(result["changes"]["shifted"] == 0)
    if planted:
        checks.append(result["base"] == {"original":0,"shifted":0,"backward":0})
        checks.append(result["gauge"] == {"original":-1,"shifted":0,"backward":1})
        result["nonzero_base_faces"] = [[*k, v] for k,v in initial_faces.items() if v]
        result["nonzero_gradient_edges"] = [[*k, v] for k,v in d.items() if v]
    result["exact_checks"] = checks
    result["pass"] = all(checks)
    return result


def smooth_field(l, name):
    a = {}
    h = 2*pi/l
    for s in sites(l):
        x, y, z = (q*h for q in s)
        if name == "abc":
            values = ((sin(z)+cos(y))*h, (sin(x)+cos(z))*h, (sin(y)+cos(x))*h)
        elif name == "right":
            values = (0., sin(x)*h, cos(x)*h)
        elif name == "left":
            values = (0., cos(x)*h, sin(x)*h)
        elif name == "unlinked":
            values = (0., cos(x)*h, 0.)
        else:
            values = (0., 0., 0.)
        for i, value in enumerate(values):
            a[key(s, i)] = value
    return a


def historical():
    cases = [("abc", l, 12*pi*pi*l*sin(2*pi/l)) for l in (16,24,32,48)]
    cases += [("right",4,16*pi*pi),("left",4,-16*pi*pi),("unlinked",4,0.),("zero",4,0.)]
    rows = []
    for name, l, target in cases:
        a = smooth_field(l, name)
        vals = all_pairs(a, curl(a,l), l, False)
        tol = 1e-9*max(1.,abs(target))
        rows.append({"name":name,"L":l,"target":target,**vals,"tolerance":tol,
                     "pass":all(abs(v-target)<=tol for v in vals.values())})
    return rows


def oblique(l):
    ks, aa, bb = (1,2,3), (2,-1,0), (3,6,-5)
    h = 2*pi/l
    a, phi = {}, {}
    for s in sites(l):
        theta = h*sum(x*y for x,y in zip(ks,s))
        phi[s] = sin(theta)
        for i,k in enumerate(ks):
            end = theta+k*h
            a[key(s,i)] = (aa[i]*(sin(end)-sin(theta))+bb[i]*(cos(theta)-cos(end)))/k
    return a, phi


def smooth_comparison():
    target = -70*(2*pi)**3
    rows = []
    for l in (12,24,48):
        a, phi = oblique(l)
        shifted = add(a, gradient(phi,l))
        f, ff = curl(a,l), curl(shifted,l)
        vals, vals_g = all_pairs(a,f,l,False), all_pairs(shifted,ff,l,False)
        change = {k:vals_g[k]-v for k,v in vals.items()}
        face_diff = max(abs(f[k]-ff[k]) for k in f)
        tol = 1e-10*max(1.,abs(vals["shifted"]))
        rows.append({"name":"oblique", "L":l, "continuum":target, "base":vals, "gauge":vals_g,
                     "change":change, "max_face_gauge_difference":face_diff,
                     "relative_errors":{k:abs(v-target)/abs(target) for k,v in vals.items()},
                     "gauge_tolerance":tol, "gauge_pass":face_diff<=1e-12 and abs(change["shifted"])<=tol})
    errors = [r["relative_errors"]["shifted"] for r in rows]
    reductions = [errors[i]/errors[i+1] if errors[i+1] else None for i in range(2)]
    score = all(r["gauge_pass"] for r in rows) and errors[-1]<.10 and all(
        errors[i]>=1.5*errors[i+1] for i in range(2))
    return {"rows":rows,"shifted_error_reductions":reductions,"pass":score}


def main():
    output = {"registration":REGISTRATION,"source":SOURCE}
    output["historical"] = historical()
    output["R0_prototype"] = all(r["pass"] for r in output["historical"])
    # No new comparison is evaluated if the historical reproduction fails.
    if output["R0_prototype"]:
        output["planted"] = integer_compare(3,True)
        output["R1_exact"] = output["planted"]["pass"]
        output["matrices"] = [matrix_audit(l) for l in (3,4,5)]
        output["dense"] = [integer_compare(l) for l in (4,5)]
        output["R2_exact"] = all(r["pass"] for r in output["matrices"]+output["dense"])
        output["smooth"] = smooth_comparison()
        output["R3_floating"] = output["smooth"]["pass"]
    path = HERE/"receipts"/"study.json"
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        raise RuntimeError(f"preserve existing receipt: {path.name}")
    path.write_text(json.dumps(output, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(output, indent=2, allow_nan=False))
    return 0 if all(output.get(g, False) for g in ("R0_prototype","R1_exact","R2_exact","R3_floating")) else 1


if __name__ == "__main__":
    sys.exit(main())
