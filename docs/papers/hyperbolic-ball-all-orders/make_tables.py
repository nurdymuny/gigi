"""LaTeX tables for the paper, generated from the coefficient rule (exact, symbolic) and the certificate receipts."""
import csv
import math
from decimal import Decimal
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
TAB = HERE / "tables"
Z = {m: sp.Symbol(f"Z{m}") for m in range(3, 20, 2)}


def coefficients(p, nmax):
    """C_N for alpha = 1/2 (p = None, the disk) or alpha = p + 1/2 (n = 2p + 2), N = 2..nmax, exact in zeta symbols."""
    u = sp.Symbol("u")
    g = sp.Integer(0)
    for m in range(3, nmax - 1, 2):
        diff = (2 ** m - 2) * Z[m]
        if p:
            diff -= 2 ** m * sum(sp.Rational(1, (2 * j + 1) ** m) for j in range(p))
        g += sp.Integer(-1) ** ((m + 1) // 2) * diff / m * u ** m
    base = sp.Poly(sp.pi + g, u)
    out, power = {}, sp.Poly(1, u)
    for N in range(1, nmax + 1):
        power = sp.Poly(sp.expand(power.as_expr() * base.as_expr()), u)
        power = sp.Poly(sum(c * u ** k for (k,), c in power.terms() if k <= nmax), u)
        if N >= 2:
            out[N] = sp.factor_terms(sp.expand(sp.Rational(2, N) * power.coeff_monomial(u ** (N - 2))))
    return out


def tex(expr):
    s = sp.latex(expr)
    for m in Z:
        s = s.replace(f"Z_{{{m}}}", rf"\zeta({m})")
    return s


def coeff_table(name, C, Ns):
    with (TAB / name).open("w", encoding="utf-8", newline="\n") as fh:
        print(r"\begin{tabular}{@{}rl@{}}", r"\toprule", r"$N$ & $C_N$ \\", r"\midrule", sep="\n", file=fh)
        for N in Ns:
            print(f"{N} & ${tex(C[N])}$ \\\\", file=fh)
        print(r"\bottomrule", r"\end{tabular}", sep="\n", file=fh)


def sci(x):
    m, e = f"{float(x):.1e}".split("e")
    return f"${m}\\times10^{{{int(e)}}}$"


def cert_table():
    rows = list(csv.DictReader(open(HERE / "checks" / "certified-all-dimensions.csv")))
    cover = {r["n"]: r for r in csv.DictReader(open(HERE / "checks" / "all-radii-cover.csv"))}
    with (TAB / "certified.tex").open("w", encoding="utf-8", newline="\n") as fh:
        print(r"\begin{tabular}{@{}rrrrrr@{}}", r"\toprule", sep="\n", file=fh)
        print(r"$n$ & $R_n$ & intervals in $[R_n,1000]$ & $R=10$ & $R=20$ & $R=40$ \\", r"\midrule", sep="\n", file=fh)
        for n in map(str, range(2, 11)):
            hw = {float(r["R"]): r["certified_half_width"] for r in rows if r["n"] == n}
            cells = [n, cover[n]["R_n"], cover[n]["intervals"], *(sci(hw[R]) for R in (10.0, 20.0, 40.0))]
            print(" & ".join(cells) + r" \\", file=fh)
        print(r"\bottomrule", r"\end{tabular}", sep="\n", file=fh)
    with (TAB / "values.tex").open("w", encoding="utf-8", newline="\n") as fh:
        print(r"\begin{tabular}{@{}rrll@{}}", r"\toprule", sep="\n", file=fh)
        print(r"$n$ & $R$ & $\lambda_1(R)$, certified digits & half-width \\", r"\midrule", sep="\n", file=fh)
        for r in rows:
            if r["n"] in ("2", "4", "6") and float(r["R"]) in (10.0, 20.0):
                hwv = float(r["certified_half_width"])
                places = int(-math.log10(hwv))                 # keep only digits the enclosure certifies
                val = f"{Decimal(r['lambda1_from_series']):.{places}f}"
                print(f"{r['n']} & {int(float(r['R']))} & ${val}$ & {sci(hwv)} \\\\", file=fh)
        print(r"\bottomrule", r"\end{tabular}", sep="\n", file=fh)


def main():
    TAB.mkdir(exist_ok=True)
    disk = coefficients(None, 14)
    ref = {5: 4 * sp.pi ** 4 * Z[3], 11: 240 * Z[3] ** 3 * sp.pi ** 8 - sp.Rational(340, 3) * Z[9] * sp.pi ** 10,
           12: (792 * Z[3] * Z[7] + 396 * Z[5] ** 2) * sp.pi ** 10}
    for N, v in ref.items():
        assert sp.expand(disk[N] - v) == 0, N
    coeff_table("disk-coefficients.tex", disk, [N for N in range(2, 15) if N not in (3, 4, 6)])
    coeff_table("n4-coefficients.tex", coefficients(1, 11), [5, 7, 8, 9, 10, 11])
    cert_table()
    print("wrote", sorted(p.name for p in TAB.glob("*.tex")))


if __name__ == "__main__":
    main()
