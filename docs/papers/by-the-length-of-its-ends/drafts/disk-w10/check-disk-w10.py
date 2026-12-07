"""Compare the next disk term on the three saved first-root values."""

import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path

import mpmath as mp


BASELINE_SHA = "1dbb64de2237231a5164c6387d37bfbfad581e5b256c3ad50b30ffb0c82e1a9c"
HERE = Path(__file__).resolve().parent


def fixed(x, places):
    return f"{Decimal(mp.nstr(x, 45)):.{places}f}"


def main():
    baseline = (HERE.parent / "disk-w9" / "disk-w9-rows.csv").read_bytes().replace(b"\r\n", b"\n")
    if sha256(baseline).hexdigest() != BASELINE_SHA:
        raise ValueError("the three-root input differs from the pinned ninth-order draft")
    prior = list(csv.DictReader(StringIO(baseline.decode("ascii"))))
    if [int(row["R"]) for row in prior] != [40, 80, 160]:
        raise ValueError("expected the original three saved first-root checks")

    mp.mp.dps = 60
    coefficient = -216 * mp.zeta(3) * mp.zeta(5) * mp.pi**8
    rows = []
    for row in prior:
        radius = int(row["R"])
        W = radius + 2 * mp.log(2)
        saved = mp.mpf(row["S_saved"])
        s9 = 4 * mp.zeta(3) * mp.pi**4 - 12 * mp.zeta(5) * mp.pi**6 / W**2
        s9 += 28 * mp.zeta(3)**2 * mp.pi**6 / W**3 + 36 * mp.zeta(7) * mp.pi**8 / W**4
        step = coefficient / W**5
        s10 = s9 + step
        e9, e10 = saved - s9, saved - s10
        if abs(s9 - mp.mpf(row["S9"])) > mp.mpf("1e-21") or abs(e9 - mp.mpf(row["E9"])) > mp.mpf("1e-21"):
            raise ValueError(f"ninth-order baseline mismatch at R={radius}")
        if not e10 > e9:
            raise ValueError(f"the tenth-order term did not lower the prediction at R={radius}")
        rows.append((radius, saved, s9, s10, step, e9, e10, abs(e9 / e10)))

    with (HERE / "disk-w10-rows.csv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("R", "S_saved", "S9", "S10", "S10_minus_S9", "E9", "E10", "abs_E9_over_E10"))
        writer.writerows((r, *(mp.nstr(value, 24) for value in values)) for r, *values in rows)
    with (HERE / "disk-w10-table.tex").open("w", encoding="ascii", newline="\n") as stream:
        print(r"\begin{tabular}{@{}rrrrr@{}}", r"\toprule", sep="\n", file=stream)
        print(r"$R$ & $S_{10}-S_9$ & $E_9$ & $E_{10}$ & $|E_9|/|E_{10}|$ \\", file=stream)
        print(r"\midrule", file=stream)
        for r, _, _, _, step, e9, e10, ratio in rows:
            cells = [str(r), *("$" + fixed(value, 10) + "$" for value in (step, e9, e10)), "$" + fixed(ratio, 2) + "$"]
            print(" & ".join(cells) + r" \\", file=stream)
        print(r"\bottomrule", r"\end{tabular}", sep="\n", file=stream)
    print("PASS: pinned three-root input, ninth-order baseline and downward tenth-order correction.")


if __name__ == "__main__":
    main()
