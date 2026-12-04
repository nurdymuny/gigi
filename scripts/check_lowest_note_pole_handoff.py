"""Verify archived pole receipts; optionally check the retained Gauss matrix."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

BUNDLE = Path(__file__).resolve().parents[1] / "research/lowest-note-pole-work-20261203"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_manifest(path):
    names = set()
    for row in (path / "MANIFEST.txt").read_text(encoding="utf-8").splitlines():
        sha, name = row.split("  ", 1)
        file = path / name
        require(file.resolve().is_relative_to(path.resolve()), "invalid manifest path")
        require(name not in names and hashlib.sha256(file.read_bytes()).hexdigest() == sha,
                f"manifest mismatch: {name}")
        names.add(name)
    require(len(names) == 47 and len([n for n in names if n.endswith(".npz")]) == 8,
            "incomplete handoff inventory")
    return len(names)


def read(path, name):
    return json.loads((path / (name + ".json")).read_text(encoding="utf-8"))


def check_saved(path):
    import numpy as np

    finite = read(path, "finite_dk")
    x = np.sqrt(finite["eps"])
    y = np.array(finite["by_cutoff"]["165"]["dk_eps"])
    free = np.linalg.lstsq(np.vander(x, 6, increasing=True), y, rcond=None)[0][0]
    fixed = np.linalg.lstsq(np.vander(x, 6, increasing=True)[:, [0, 2, 3, 4, 5]],
                            y + 23.2663*x, rcond=None)[0][0]
    require(abs(free-finite["primary"]) < 1e-10 and abs(fixed-finite["control"]) < 1e-10,
            "finite-part replay differs")
    require(abs(free-fixed) < 0.02 and abs(free-finite["raw"]-0.111) < 0.02,
            "registered finite-part gate missed")
    static = read(path, "static_log_check")
    for key in ("Helike", "breathing"):
        row = static[key]
        ratio = np.polynomial.polynomial.polyfit(np.sqrt(np.asarray(static["s"])),
                                                  row["PhiH"], 5)[0]/(static["beta"]*row["K"])
        require(abs(ratio-row["ratio"]) < 1e-10 and abs(ratio-1) < 0.002,
                f"static logarithm failed: {key}")
    pair = read(path, "pair_terms_pole")
    require(abs(pair["limit"]["C2"]) < 1e-4
            and abs(pair["limit"]["C4"]-1) > 1e-4
            and abs(pair["limit"]["quantum j=4"]-2) > 1e-4,
            "the archived failed prediction was not preserved")
    split = read(path, "kinetic_nu_split")
    return dict(archived_files=verify_manifest(path), remainder=free,
                residual_difference=split["allocation"]["Delta_k_R"],
                finite_gate_residuals=[float(free-fixed), float(free-finite["raw"]-0.111)],
                failed_pair_limits=pair["gate7"])


def retained_matrix(path):
    import numpy as np

    sys.path.insert(0, str(path))
    import pair_terms_pole as pairs

    qrule = pairs.pgc.rule()
    phi = {j: pairs.pgc.basis(j, *qrule[:3]) for j in (0, 2, 4, 6)}
    names = ("H2", "C2", "C4")
    out = {}
    for g2, saved in pairs.pev.REBUILT.items():
        a, b = saved["M"]
        state = pairs.build(np.diag([a, b, b]), pairs.S0, qrule, phi)
        psi = [pairs.pair_state(state, pairs.PAIRS[k], state["Kp"][k])[0] for k in names]
        w = state["w"]
        ww = np.sqrt(np.outer(w, w))
        contractions = []
        D = np.zeros((3, 3), complex)
        for t in state["t"]:
            tau = -0.5j*np.add.outer(w, w)*t/ww
            X = t*(w[None, :]-w[:, None])/ww
            kk = 0.25*(X@X.conj().T)
            kappa = 0.5*X@state["Cbar"]
            contractions.extend(abs(np.vdot(kappa, v)) for v in psi)
            charge = [tau@v+v@tau.T for v in psi]
            for i in range(3):
                for j in range(3):
                    D[i, j] += np.vdot(charge[i], charge[j])+2*np.vdot(psi[i], kk@psi[j])
        # The anomalous two-to-vacuum matrix element is invisible to the
        # diagonal norm formula, so check its vanishing directly.
        require(max(contractions) < 1e-10, "nonzero anomalous pair contraction")
        diagonal = pairs.charges(state)
        require(np.max(abs(np.diag(D)-[diagonal[k] for k in names])) < 1e-10,
                "polarized Gauss form does not recover its diagonal")
        off = float(np.max(abs(D-np.diag(np.diag(D)))))
        require(off < 1e-10, "off-diagonal retained-pair Gauss coupling")
        out[str(g2)] = dict(nu=state["info"]["nu"], diagonal=np.diag(D).real.tolist(),
                            max_off_diagonal=off, max_pair_to_vacuum=max(contractions))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", action="store_true", help="also evaluate two small Gauss matrices")
    parser.add_argument("--out", type=Path, help="write a new receipt")
    args = parser.parse_args()
    result = check_saved(BUNDLE)
    if args.matrix:
        result["retained_matrix"] = retained_matrix(BUNDLE)
    payload = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.out:
        with args.out.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(payload)
    print(payload, end="")


if __name__ == "__main__":
    main()
