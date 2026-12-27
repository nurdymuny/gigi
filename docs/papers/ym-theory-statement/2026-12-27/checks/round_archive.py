"""Reproduce the quoted summaries from saved JSON only. Requires mpmath.

The original tower scan uses double-precision least squares. Here the
stored decimal outputs are read as given, and the small linear systems
are solved at 50 digits to avoid rounding the secants before interpolation.
This does not add precision to the underlying tower data.
"""

import json
from pathlib import Path

from mpmath import mp

mp.dps = 50
ROOT = Path(__file__).resolve().parents[1] / "evidence/research/berger-tower-20261225"


def rows(tag):
    text = (ROOT / ("tower_t"+tag+".json")).read_text(encoding="utf-8")
    obj = json.loads(text, parse_float=mp.mpf)
    if obj["t"] != mp.mpf(tag) or len(obj["sums"]) != 7:
        raise ValueError("Unexpected archive row: "+tag)
    return sorted((mp.sqrt(mp.mpf(s)), x, y) for s, (x, y) in obj["sums"].items())


def extrapolate(tag):
    data = rows(tag)
    intercepts = []
    for terms in (4, 5):
        for count in range(terms, 8):
            samples = data[:count]
            M = mp.matrix([[b**p for p in range(terms)] for b, _, _ in samples])
            rhs = mp.matrix([x-y for _, x, y in samples])
            fit = mp.lu_solve(M.T*M, M.T*rhs)
            intercepts.append(fit[0])
    return mp.fsum(intercepts)/len(intercepts), max(intercepts)-min(intercepts)


def verify(actual, target, digits):
    if abs(actual-mp.mpf(target)) >= mp.power(10, -digits)/2:
        raise ArithmeticError((actual, target))


for tag, reported in (("3", "-0.932657"), ("4.5", "-1.660158")):
    mean, spread = extrapolate(tag)
    verify(mean, reported, 6)
    if tag == "3":
        verify(spread, "0.000033", 6)
    print("t =", tag, "mean", mp.nstr(mean, 10), "spread", mp.nstr(spread, 6))

secants = []
for tag in ("1.02", "1.05", "1.1", "1.2"):
    u = mp.mpf(tag)-1
    secants.append((u, extrapolate(tag)[0]/u))
at_zero = mp.fsum(y*mp.fprod(v/(v-u) for v, _ in secants if v != u)
                  for u, y in secants)
exact = mp.mpf(41)/96+mp.zeta(5)-8*mp.zeta(3)/5
verify(at_zero, "-0.459286", 6)
verify(exact, "-0.459280", 6)
print("Cubic at zero", mp.nstr(at_zero, 12), "B.10", mp.nstr(exact, 12))

h = mp.mpf(11)/144+mp.mpf(11)/6*(mp.log(2)-mp.euler/2)+5*mp.zeta(3)/6
table = ("-2.861", "-2.973", "-3.046", "-3.094", "-3.126", "-3.148", "-3.163")
predicted = ("-2.930", "-3.009", "-3.064", "-3.103", "-3.130", "-3.150", "-3.164")
print("k   archived Q   two-term prediction")
for k, (b, x, _) in enumerate(reversed(rows("1"))):
    if abs(b*b-mp.mpf("0.01")/2**k) > mp.mpf("1e-44"):
        raise ValueError("Unexpected cutoff order")
    Q = (x-11*mp.log(b)/6-h-b/(2*mp.sqrt(mp.pi))+17*b*b/6)/b**3
    pred = -17/(3*mp.sqrt(mp.pi))+8*b/3
    verify(Q, table[k], 3)
    verify(pred, predicted[k], 3)
    print(k, mp.nstr(Q, 10), mp.nstr(pred, 10))
