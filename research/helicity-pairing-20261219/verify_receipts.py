"""Check archived helicity receipts without any new computation."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RECEIPTS = ROOT / "receipts"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    manifest = {}
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8-sig").splitlines():
        digest, name = line.split("  ", 1)
        require(Path(name).name == name and name not in manifest, "invalid manifest")
        manifest[name] = digest
    require(set(manifest) == {p.name for p in RECEIPTS.iterdir() if p.is_file()},
            "receipt inventory mismatch")
    for name, digest in manifest.items():
        require(hashlib.sha256((RECEIPTS / name).read_bytes()).hexdigest() == digest,
                f"receipt hash mismatch: {name}")

    study = json.loads((RECEIPTS / "study.json").read_text(encoding="utf-8"))
    require(study["registration"] == "4ac7035108c7bb9d222bb2f2a043bb502f09f3b0",
            "registration pin mismatch")
    require(study["source"] == "ff87d8e484c922050f43a896e669f83d010c9db4",
            "kernel pin mismatch")
    for gate in ("R0_prototype", "R1_exact", "R2_exact", "R3_floating"):
        require(study[gate] is True, f"{gate} failed")
    require(study["planted"]["base"] == dict(original=0, shifted=0, backward=0)
            and study["planted"]["gauge"] == dict(original=-1, shifted=0, backward=1),
            "integer counterexample mismatch")
    require([row["L"] for row in study["matrices"]] == [3, 4, 5],
            "matrix grid inventory mismatch")
    for row in study["matrices"]:
        counts = row["GTPC_nonzero"]
        require(row["CG_nonzero"] == counts["1"] == 0
                and counts["0"] > 0 and counts["-1"] > 0, "incidence gate failed")
    smooth = study["smooth"]
    errors = [r["relative_errors"]["shifted"] for r in smooth["rows"]]
    require([r["L"] for r in smooth["rows"]] == [12, 24, 48]
            and all(r["gauge_pass"] for r in smooth["rows"])
            and errors[-1] < .10
            and all(errors[i] >= 1.5 * errors[i+1] for i in range(2)),
            "smooth gate failed")
    native = json.loads((RECEIPTS / "native-comparison.json").read_text(encoding="utf-8"))
    require(native["pass"] and native["expected_rows"] == native["actual_rows"] == 20
            and not native["missing"] and not native["unexpected"]
            and len(native["rows"]) == 20 and all(r["pass"] for r in native["rows"])
            and sum(r["exact_integer"] for r in native["rows"]) == 6,
            "native comparison failed")
    for name, marker in [
        ("R0-original-tests.log", "12 passed; 0 failed; 1 ignored"),
        ("R0-l48.log", "1 passed; 0 failed; 0 ignored"),
        ("native-probe.log", "1 passed; 0 failed; 0 ignored"),
    ]:
        require(marker in (RECEIPTS / name).read_text(encoding="utf-8-sig"),
                f"native test status mismatch: {name}")
    print(f"{len(manifest)} hashes verified; R0-R3 PASS; 13 historical tests; "
          "20/20 native rows (6 exact integer).")


if __name__ == "__main__":
    main()
