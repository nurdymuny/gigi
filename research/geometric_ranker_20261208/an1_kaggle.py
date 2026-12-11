"""AN1 analog channel for the Kaggle probe (REGISTRATION-ANALOG-AN1.md; results ANALOG-AN1-RESULTS.md).

B0's frozen inference (run_baseline.run, unchanged code paths) plus, per query: one-step analogs of the top-5
predicted-logit library parents per operation (library = pool src 1 minus the np fold, embedded), seven fixed SMARTS,
products standardised, de-duplicated against the B0 list, mass-checked at 10 ppm, at most 50 in the registered order
(parent score, then operation, then site); B0's five-head ensemble ranks base U products through a per-query mini pool.
`rank_group` is the shared per-query step; the Mac parity control runs it on the Tier 0 queries.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np

MASS = dict(C=12.0, H=1.00782503207, N=14.0030740048, O=15.99491461956, S=31.97207100)
OPS = {
    "hydroxylation": (dict(O=1), ["[CX4;!H0:1]>>[C:1]O", "[c;H1:1]>>[c:1]O"]),
    "dehydroxylation": (dict(O=-1), ["[#6:1][OX2H1]>>[#6:1]"]),
    "methylation": (dict(C=1, H=2), ["[OX2H1:1]>>[O:1]C", "[NX3;H1,H2;!$(NC=O):1]>>[N:1]C"]),
    "demethylation": (dict(C=-1, H=-2), ["[#6:2][OX2:1][CH3]>>[#6:2][O:1]", "[NX3:1][CH3]>>[N:1]"]),
    "reduction": (dict(H=2), ["[C:1]=[C:2]>>[C:1][C:2]", "[#6:1]=[O:2]>>[#6:1][O:2]"]),
    "acetylation": (dict(C=2, H=2, O=1), ["[OX2H1:1]>>[O:1]C(C)=O"]),
    "deacetylation": (dict(C=-2, H=-2, O=-1), ["[O:1]C(=O)[CH3]>>[O:1]"]),
}
TOP_PARENTS, CAP, PPM = 5, 50, 10.0


def delta(d):
    return sum(MASS[e] * n for e, n in d.items())


class Channel:
    def __init__(self, pool_meta, pool_fp, pool_frag_mass, pool_frag_off, bits, np_keys, helpers, package, nbits):
        from rdkit import RDLogger
        from rdkit.Chem import AllChem
        RDLogger.DisableLog("rdApp.*")
        self.pool, self.fp, self.fm, self.fo, self.bits = pool_meta, pool_fp, pool_frag_mass, pool_frag_off, bits
        src, key = pool_meta.src.to_numpy(), pool_meta.key.to_numpy()
        self.lib = np.flatnonzero((src == 1) & ~np.isin(key, list(np_keys)))
        self.lib_mass = pool_meta.mass.to_numpy(float)[self.lib]
        self.rx = {op: [AllChem.ReactionFromSmarts(s) for s in sm] for op, (_, sm) in OPS.items()}
        self.helpers, self.package, self.nbits = helpers, package, nbits

    def generate(self, zq, measured, listed):
        from rdkit import Chem
        chem, canon = self.helpers.chem, self.helpers.canonicalize
        seen, prods, queue = set(listed), [], []
        for oi, (op, (d, _)) in enumerate(OPS.items()):
            dm = delta(d)
            cand = set()
            for m in measured:
                t = m - dm
                lo = np.searchsorted(self.lib_mass, t - PPM * 1e-6 * m)
                hi = np.searchsorted(self.lib_mass, t + PPM * 1e-6 * m, side="right")
                cand.update(range(int(lo), int(hi)))
            if not cand:
                continue
            pids = self.lib[np.array(sorted(cand))]
            f = np.unpackbits(np.asarray(self.fp[pids]), axis=1)[:, :self.nbits].astype(np.float64)
            sc = f @ zq
            o = np.lexsort((pids, -sc))[:TOP_PARENTS]
            queue += [(-float(sc[k]), oi, int(pids[k]), op) for k in o]
        for _, _, p, op in sorted(queue):
            mol = Chem.MolFromSmiles(self.pool.smiles.iloc[p])
            if mol is None:
                continue
            for r in self.rx[op]:
                for prod in r.RunReactants((mol,)):
                    pm = prod[0]
                    try:
                        Chem.SanitizeMol(pm)
                        smi = chem.standardize_smiles(Chem.MolToSmiles(pm))
                    except Exception:
                        continue
                    if not smi:
                        continue
                    props = chem.mol_props(smi)
                    if props is None or not any(abs(props[1] - m) / m * 1e6 <= PPM for m in measured):
                        continue
                    ident = canon(smi)
                    if not ident or ident in seen:
                        continue
                    seen.add(ident)
                    prods.append(dict(smiles=smi, identity=ident, op=op, parent=p))
                    if len(prods) >= CAP:
                        return prods
        return prods

    def rank_group(self, group, z, e, base_pids, base_ids):
        """Returns (ordered identities, ordered smiles, n_products) for base list U analogs, ranked by B0."""
        import pandas as pd
        import inference_adapter as IA
        from baseline_head import score_ensemble, stable_order
        chem, frag = self.helpers.chem, self.helpers.frag
        measured = np.asarray(chem.neutral_mass([r["precursor_mz"] for r in group.rows], [r["adduct"] for r in group.rows]), float)
        measured = measured[np.isfinite(measured) & (measured > 0)]
        zq = np.asarray(z[group.start:group.start + group.singles], np.float64).mean(axis=0)
        prods = self.generate(zq, measured, base_ids)
        rows, fps, frags = [], [], []
        for p in base_pids:
            p = int(p)
            rows.append((self.pool.smiles.iloc[p], float(self.pool.mass.iloc[p]), self.pool.formula.iloc[p]))
            fps.append(np.asarray(self.fp[p]))
            frags.append(np.asarray(self.fm[self.fo[p]:self.fo[p + 1]], np.float64))
        for d in prods:
            rec = chem.struct_record(d["smiles"], self.bits)
            if rec is None:
                continue
            rows.append((d["smiles"], float(rec["mass"]), rec["formula"]))
            fps.append(rec["fp"])
            frags.append(np.asarray(frag.fragments_for_smiles(d["smiles"]), np.float64))
        order = np.argsort([r[1] for r in rows], kind="stable")
        mp = pd.DataFrame([rows[i] for i in order], columns=["smiles", "mass", "formula"])
        off = np.r_[0, np.cumsum([len(frags[i]) for i in order])].astype(np.int64)
        assets = IA.CandidateAssets(mp, np.stack([fps[i] for i in order]),
                                    np.concatenate([frags[i] for i in order]).astype(np.float32) if off[-1] else np.zeros(0, np.float32),
                                    off, self.nbits)
        keep = IA.mass_candidates
        IA.mass_candidates = lambda masses, observed: np.arange(len(masses), dtype=np.int64)
        try:
            ev = IA.build_evidence(group, z, e, assets, self.helpers)
        finally:
            IA.mass_candidates = keep
        s = score_ensemble(self.package, ev.base8, ev.baseline)
        o = stable_order(s, ev.identities)
        return [ev.identities[k] for k in o], [str(mp.iloc[int(ev.pids[k])].smiles) for k in o], len(prods)


def run_an1(input_path, asset_manifest_path, asset_manifest_sha, head_path, head_sha, roots, working, np_keys_path,
            device="cuda"):
    """B0's run() with the analog step inserted per query (same verification, encoder, evidence and contract)."""
    import pandas as pd
    import rdkit
    import torch
    from runtime_assets import load_manifest, verify_assets, import_helpers, sha256
    from inference_adapter import (Helpers, CandidateAssets, FPNetEncoder, prepare_views, build_evidence,
                                   canonical_identity, NoCandidatesError)
    from baseline_head import load_package
    from run_baseline import read_measurements
    from submission_contract import write_submission
    t0 = time.perf_counter()
    working = Path(working)
    working.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(asset_manifest_path, asset_manifest_sha)
    if rdkit.__version__ != manifest["rdkit_version"]:
        raise ValueError("official RDKit version mismatch before inference")
    paths = verify_assets(manifest, roots)
    package = load_package(head_path, head_sha)
    helpers = Helpers(*import_helpers(paths, working / "verified-code"))
    bits = np.load(paths["pool_bits"], allow_pickle=False)
    if not np.array_equal(bits, np.load(paths["fold_bits"], allow_pickle=False)):
        raise ValueError("candidate/encoder bit ordering mismatch")
    encoder = FPNetEncoder(paths["checkpoint"], manifest["assets"]["checkpoint"]["sha256"], helpers, device=device,
                           batch_size=manifest["encoder"]["batch_size"])
    pool = pd.read_parquet(paths["pool_meta"], columns=["smiles", "mass", "formula", "src", "key"])
    fp = np.load(paths["pool_fp"], mmap_mode="r", allow_pickle=False)
    fm = np.load(paths["pool_frag_mass"], mmap_mode="r", allow_pickle=False)
    fo = np.load(paths["pool_frag_off"], mmap_mode="r", allow_pickle=False)
    assets = CandidateAssets(pool[["smiles", "mass", "formula"]], fp, fm, fo, encoder.nbits)
    np_keys = json.loads(Path(np_keys_path).read_text())
    assert len(np_keys) == 265
    ch = Channel(pool, fp, fm, fo, bits, np_keys, helpers, package, encoder.nbits)
    frame = read_measurements(Path(input_path))
    plan = prepare_views(frame, helpers)
    z, e = encoder.infer(plan.items)
    predictions, nprod = [], []
    for i, group in enumerate(plan.groups):
        ev = build_evidence(group, z, e, assets, helpers)
        ids, smiles, n = ch.rank_group(group, z, e, ev.pids, list(ev.identities))
        predictions.append({"molecule_id": group.molecule_id, "smiles": ";".join(smiles[:25])})
        nprod.append(n)
        if (i + 1) % 25 == 0 or i + 1 == len(plan.groups):
            print(f"Ranked {i + 1}/{len(plan.groups)} molecules (analogs median {np.median(nprod):.0f})", flush=True)
    expected_ids = list(dict.fromkeys(frame["molecule_id"]))
    write_submission(working / "submission.csv", predictions, expected_ids, canonical_identity)
    receipt = dict(kind="b0_plus_an1_analogs", no_fitting=True, molecules=len(plan.groups), views=len(plan.items),
                   analogs_median=float(np.median(nprod)), analogs_total=int(sum(nprod)),
                   submission_sha256=sha256(working / "submission.csv"), device=device,
                   encoder_autocast_dtype=str(encoder.dtype), seconds=time.perf_counter() - t0)
    (working / "inference-audit.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2), flush=True)
    return receipt
