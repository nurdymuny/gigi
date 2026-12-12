"""Recompute both holonomy offsets at all recorded t, without the engine."""

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
PINNED = {
    "upstream-replay.zip": "4517c651388cdde37da731cd24b327e40ee69dcb5ec6fa56deb7a5018bc00952",
    "replay-source.json": "f59b3ac065400b3f82006c6f069fec785633ed284bc912920249f74993f2196d",
    "replay-public.json": "4ab802290684834841cec54b56ffef381ca9ce2410e6853d4aa9b08e4afe95af",
}


def pinned_bytes(name, root=ROOT):
    data = (root / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != PINNED[name]:
        raise ValueError(f"unexpected source bytes: {name}")
    return data


def load_pinned_rows():
    name = "replay-public.json" if (ROOT / "replay-public.json").is_file() else "replay-source.json"
    return json.loads(pinned_bytes(name))["table"]


def main():
    pinned_bytes("upstream-replay.zip")
    rows = load_pinned_rows()
    if len(rows) != 13:
        raise ValueError("expected thirteen solver runs")
    with TemporaryDirectory() as d, ZipFile(ROOT / "upstream-replay.zip") as arc:
        for name in ("poincare_closed_form.py", "poincare_berger_offsets.py"):
            (Path(d) / name).write_bytes(arc.read(name))
        sys.path.insert(0, d)
        from poincare_closed_form import offsets
        gaps = []
        for row in rows:
            a, b = offsets(row["t"])
            gaps.append(max(abs(a - row["alpha_route_A"]), abs(b - row["beta"])))
    # The floating-point replay's G7a threshold; the proof uses the separate ball run.
    if not max(gaps) <= 1e-9:
        raise ArithmeticError(f"one replay case missed tolerance: {max(gaps)}")
    print(f"PASS: 13 t values, 26 offsets. Worst recorded-versus-closed-form difference: {max(gaps):.3e}")


if __name__ == "__main__":
    main()
