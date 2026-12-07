"""Apply the eleventh-order disk term without solving for new roots."""

import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path

import mpmath as mp


BASELINE_SHA = "a306ff98629710ae6640e3ad836639c5b5cf99942f6ea836ed1966cd4567021b"
HERE = Path(__file__).resolve().parent


def fixed(x, places):
    return f"{Decimal(mp.nstr(x, 45)):.{places}f}"


def main():
    baseline = (HERE.parent / "disk-w10" / "disk-w10-rows.csv").read_bytes().replace(b"\r\n", b"\n")
    if sha256(baseline).hexdigest() != BASELINE_SHA:
        raise ValueError("the three-root input differs from the pinned tenth-order draft")
    prior = list(csv.DictReader(StringIO(baseline.decode("ascii"))))
    if [int(row["R"]) for row in prior] != [40, 80, 160]:
        raise ValueError("expected the original three saved first-root checks")

    mp.mp.dps = 65
    coefficient = 240 * mp.zeta(3)**3 * mp.pi**8 - mp.mpf(340)/3 * mp.zeta(9) * mp.pi**10
    rows = []
    for row in prior:
        radius = int(row["R"])
        W = radius + 2 * mp.log(2)
        saved = mp.mpf(row["S_saved"])
        s10 = 4 * mp.zeta(3) * mp.pi**4 - 12 * mp.zeta(5) * mp.pi**6 / W**2
        s10 += 28 * mp.zeta(3)**2 * mp.pi**6 / W**3 + 36 * mp.zeta(7) * mp.pi**8 / W**4
        s10 -= 216 * mp.zeta(3) * mp.zeta(5) * mp.pi**8 / W**5
        step = coefficient / W**6
        s11 = s10 + step
        e10, e11 = saved - s10, saved - s11
        if abs(s10 - mp.mpf(row["S10"])) > mp.mpf("1e-20") or abs(e10 - mp.mpf(row["E10"])) > mp.mpf("1e-20"):
            raise ValueError(f"tenth-order baseline mismatch at R={radius}")
        if not e11 > e10:
            raise ValueError(f"the eleventh-order term did not lower the prediction at R={radius}")
        rows.append((radius, saved, s10, s11, step, e10, e11, abs(e10/e11)))

    with (HERE / "disk-w11-rows.csv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("R", "S_saved", "S10", "S11", "S11_minus_S10", "E10", "E11", "abs_E10_over_E11"))
        writer.writerows((r, *(mp.nstr(value, 24) for value in values)) for r, *values in rows)
    with (HERE / "disk-w11-table.tex").open("w", encoding="ascii", newline="\n") as stream:
        print(r"\begin{tabular}{@{}rrrrr@{}}", r"\toprule", sep="\n", file=stream)
        print(r"$R$ & $S_{11}-S_{10}$ & $E_{10}$ & $E_{11}$ & $|E_{10}|/|E_{11}|$ \\", file=stream)
        print(r"\midrule", file=stream)
        for r, _, _, _, step, e10, e11, ratio in rows:
            cells = [str(r), *("$" + fixed(value, 11) + "$" for value in (step, e10, e11)), "$" + fixed(ratio, 2) + "$"]
            print(" & ".join(cells) + r" \\", file=stream)
        print(r"\bottomrule", r"\end{tabular}", sep="\n", file=stream)
    print(f"PASS: pinned inputs and tenth-order replay; C11 = {mp.nstr(coefficient, 16)}")


if __name__ == "__main__":
    main()
