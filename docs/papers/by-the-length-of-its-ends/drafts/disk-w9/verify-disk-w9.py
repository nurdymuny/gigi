"""Rebuild the draft table from the immutable End Length v1.0 archive."""

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from zipfile import ZipFile

import mpmath as mp


ARCHIVE_SHA = "9a1f146536acb516633f4a8cee1c3c277c4f2a1ab6017829287df4df000f1587"
MEMBER = "papers/end-length/figures/disk-refinement-values.csv"
MEMBER_SHA = "580d9e19c67356f08ed4c76c878aee487a517c2796bd44d659c703ebb765b00d"


def fixed(x, places):
    return f"{Decimal(mp.nstr(x, 45)):.{places}f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zenodo_archive", type=Path, help="the published 24950842 source/code ZIP")
    args = parser.parse_args()
    release = args.zenodo_archive.read_bytes()
    if sha256(release).hexdigest() != ARCHIVE_SHA:
        parser.error("archive does not match Zenodo 24950842 v1.0")
    with ZipFile(BytesIO(release)) as archive:
        original = archive.read(MEMBER)
    if sha256(original).hexdigest() != MEMBER_SHA:
        parser.error("disk refinement table does not match the v1.0 member")

    mp.mp.dps = 60
    source = list(csv.DictReader(StringIO(original.decode("ascii"))))
    if [int(row["R"]) for row in source] != [40, 80, 160]:
        parser.error("expected the three saved first-root checks")
    rows = []
    for row in source:
        radius = int(row["R"])
        W = radius + 2 * mp.log(2)
        saved = mp.mpf(row["W5_saved_root"])
        s8 = 4 * mp.zeta(3) * mp.pi**4 - 12 * mp.zeta(5) * mp.pi**6 / W**2 + 28 * mp.zeta(3)**2 * mp.pi**6 / W**3
        s9 = s8 + 36 * mp.zeta(7) * mp.pi**8 / W**4
        e8, e9 = saved - s8, saved - s9
        tolerance = mp.mpf("1e-23")
        if abs(s8 - mp.mpf(row["W5_predicted_through_W_minus_8"])) > tolerance:
            raise ValueError(f"published S8 check failed at R={radius}")
        if abs(e8 - mp.mpf(row["saved_minus_prediction"])) > tolerance:
            raise ValueError(f"published residual check failed at R={radius}")
        if not e9 < 0 < e8 or abs(e9) >= e8:
            raise ValueError(f"residual comparison failed at R={radius}")
        rows.append([str(radius), saved, s8, s9, e8, e9, abs(e8 / e9)])

    out = Path(__file__).resolve().parent
    labels = ("R", "S_saved", "S8", "S9", "E8", "E9", "abs_E8_over_E9")
    with (out / "disk-w9-rows.csv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(labels)
        writer.writerows([[r, *(mp.nstr(x, 25) for x in values)] for r, *values in rows])
    with (out / "disk-w9-table.tex").open("w", encoding="ascii", newline="\n") as stream:
        print(r"\begin{tabular}{@{}rrrrrrr@{}}", r"\toprule", sep="\n", file=stream)
        print(r"$R$ & $S_{\mathrm{saved}}$ & $S_8$ & $S_9$ & $E_8$ & $E_9$ & $|E_8|/|E_9|$ \\", file=stream)
        print(r"\midrule", file=stream)
        for r, *values in rows:
            cells = [r, *("$" + fixed(x, digits) + "$" for x, digits in zip(values, (6, 6, 6, 9, 9, 2)))]
            print(" & ".join(cells) + r" \\", file=stream)
        print(r"\bottomrule", r"\end{tabular}", sep="\n", file=stream)
    print("PASS: pinned archive and source table; three baseline predictions and residuals; ninth-order comparisons.")


if __name__ == "__main__":
    main()
