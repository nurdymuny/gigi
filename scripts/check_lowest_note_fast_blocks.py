"""Bounded replay of supplied Berger blocks and the static low-pair controls."""
import argparse
import gzip
import hashlib
import json
import runpy
from pathlib import Path

import numpy as np


SOURCES = {
    "fast_blocks.py": "3168725d548f797c8ad2b44db01d347236f4fe77fcdc1d0a65f8dd9799547f39",
    "t1/zp_t1.0_j120_70180727.json.gz": "036fc8b6f34d03e4bf880fae60ded51b437dba5a1235514bc88fb76eac35adee",
    "zp_t3.0_j200_61233664.json.gz": "1588b7247f649d4717bc3fcffa42d99bacb5ed20f716b63d5fb13e124e29267d",
    "deep_meta.json": "7eda9214ba53bbbe6da9d51ff79f3216483b16ec0b02e836c0de537ae12bfb7b",
}


def gate(ok, label):
    if not ok:
        raise ValueError(label)


def read_points(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)["results"]["points"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builder", type=Path)
    parser.add_argument("spectra", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    for name, sha in SOURCES.items():
        path = args.builder if name == "fast_blocks.py" else args.spectra / name
        gate(hashlib.sha256(path.read_bytes()).hexdigest() == sha, f"Source hash mismatch: {name}")
    f = runpy.run_path(str(args.builder))
    modes, basis, hessian, gauge = (f[key] for key in ("slice_modes", "slice_basis", "hessian", "gauge"))

    report = {"scope": "finite spectral replay and static magnetic derivatives only",
              "sha256": SOURCES, "numpy": np.__version__, "blocks": 0}
    maxima = dict(spectrum=0.0, orthogonal=0.0, transverse=0.0, eigenpair=0.0)
    for t, name in [(1, "t1/zp_t1.0_j120_70180727.json.gz"), (3, "zp_t3.0_j200_61233664.json.gz")]:
        points = read_points(args.spectra / name)
        gate(len(points) == 9, "Expected nine saved points in each family")
        for point in points:
            M = np.asarray(point["field"])
            for j in range(13):
                mu, V = modes(M, t, j)
                target = np.asarray(point["sectors"][j]["slice"])
                gate(mu.shape == target.shape, "Mismatched slice dimension")
                H = hessian(M, t, j)
                residuals = dict(
                    spectrum=np.max(abs(mu-target) / np.maximum(1, abs(target))),
                    orthogonal=np.max(abs(V.conj().T@V-np.eye(len(mu)))),
                    transverse=np.linalg.norm(gauge(M, t, j).conj().T@V, ord=2),
                    eigenpair=np.linalg.norm(V@(V.conj().T@H@V)-V*mu, ord=2) /
                    max(1, np.linalg.norm(H, ord=2)),
                )
                for key, value in residuals.items():
                    maxima[key] = max(maxima[key], float(value))
                report["blocks"] += 1
    for key, bound in dict(spectrum=1e-11, orthogonal=1e-12, transverse=1e-10, eigenpair=1e-12).items():
        gate(maxima[key] < bound, f"Archive comparison failed: {key}")
    report["maximum_residuals"] = maxima

    witness = []
    for t in (1, 1.5, 3, 6, 12):
        flat = np.zeros((3, 3))
        mc = 2*np.diag([1/np.sqrt(t), 1, 1])
        vac = [modes(flat, t, j)[0] for j in range(9)]
        mc_mu = modes(mc, t, 0)[0]
        gate(np.allclose(vac[2], np.repeat(mc_mu, 3), atol=1e-11, rtol=1e-11),
             "Flat j=2 block does not match j=0 at winding one after removing colour copies")
        jmin = min(range(1, 9), key=lambda j: vac[j][0])
        witness.append(dict(t=t, minima_j0_to_j2=[float(w[0]) for w in vac[:3]],
                            min_fast_sector_through_j8=jmin, mc_slice=mc_mu.tolist()))
    report["flat_gauge_witness"] = witness

    M = np.asarray(points[0]["field"])
    Hdir = (np.asarray(points[1]["field"])-np.asarray(points[2]["field"]))/0.1
    Cdir = (np.asarray(points[5]["field"])-np.asarray(points[6]["field"]))/0.1
    slow = 2*np.asarray(json.loads((args.spectra/"deep_meta.json").read_text())["omega"])[[3, 5]]
    report["control"] = {"M": M.tolist(), "sourced_slow_frequencies_YM_units": slow.tolist(), "pairs": []}

    for j, expected_mu, expected_charge in [(4, 1.284379845305, [0]), (2, 1.292394741229, [-1, 1])]:
        mu, V = modes(M, 3, j)
        cluster = V[:, abs(mu-mu[0]) < 1e-8]
        P = V@V.conj().T
        B = P@hessian(M, 3, j)@P
        S = f["EPS"][:, 0, :]
        C = 1j*(np.kron(np.kron(S, np.eye(3)), np.eye(j+1))
                + np.kron(np.kron(np.eye(3), S), np.eye(j+1))
                + np.kron(np.eye(9), -1j*f["spin"](j)[0]))
        gate(np.linalg.norm(C@B-B@C) < 1e-9, "Charge does not commute with the control block")
        charge, rotation = np.linalg.eigh(cluster.conj().T@C@cluster)
        gate(len(charge) == len(expected_charge) and np.allclose(charge, expected_charge, atol=1e-9),
             "Wrong axial charges of the bottom cluster")
        gate(abs(mu[0]-expected_mu) < 1e-10, "Wrong bottom eigenvalue")
        cluster = cluster@rotation

        def compressed(field):
            N = basis(field, 3, j)
            Pfield = N@N.conj().T
            return Pfield@hessian(field, 3, j)@Pfield

        derivatives = []
        for delta in (1e-4, 5e-5, 2.5e-5):
            dH, dC = [cluster.conj().T@(compressed(M+delta*direction)
                        - compressed(M-delta*direction))@cluster/(2*delta) for direction in (Hdir, Cdir)]
            gate(np.max(abs(np.diag(dH))) < 1e-7, "Forbidden Helike diagonal derivative")
            if j == 4:
                gate(abs(dC[0, 0]-2.67261038) < 1e-6, "Missing j=4 breathing derivative")
            if j == 2:
                gate(abs(abs(dH[0, 1])-0.41571694) < 1e-6, "Missing j=2 Helike off-diagonal derivative")
                gate(abs(dC[0, 1]) < 1e-7, "Forbidden j=2 breathing off-diagonal derivative")
            derivatives.append(dict(step=delta, helike_abs=abs(dH).tolist(), breathing_abs=abs(dC).tolist()))
        delta_pair = 2*np.sqrt(mu[0])
        report["control"]["pairs"].append(dict(j=j, mu=float(mu[0]), charge=charge.tolist(),
                                              pair_frequency=float(delta_pair),
                                              detuning=(delta_pair-slow).tolist(),
                                              derivatives=derivatives))
    report["status"] = "PASS"
    output = json.dumps(report, indent=2)
    if args.out:
        with args.out.open("x", encoding="utf-8") as stream:
            stream.write(output + "\n")
    print(output)


if __name__ == "__main__":
    main()
