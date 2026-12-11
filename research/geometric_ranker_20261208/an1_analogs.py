"""AN1 (REGISTRATION-ANALOG-AN1.md, registered before this code): one-step analogs of retrieved relatives, ranked by B0.

Per query (250 Enveda NP, Windows encoder export): measured neutral masses; for each of 7 operations, library parents
(src 1 minus the np fold) within 10 ppm of m - Delta ranked by predicted logits f.z (z = mean of the single views),
top 5; SMARTS applied at every site; products standardised, score_key-deduplicated, mass-checked, not already in the
base list, capped at 50. B0 (five-head ensemble, unchanged evidence code) ranks base(+/- truth) U products through a
per-query mini pool. Control C0: with no products and truth present, MRR reproduces Tier 0 (0.5550) exactly.
Aggregates only are written to git (an1-results.json); products stay private (~/casmi26-data/an1/).
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
B0DIR = Path.home() / "casmi26-data/workspace/gigi/research/casmi_submission_readiness_20261207/baseline-v1"
CACHE = Path.home() / "casmi26-data/workspace/cache"
V2 = CACHE / "baseline/assets/casmi26-v2-pool"
T0 = Path.home() / "casmi26-data/tier0"
OUT = Path.home() / "casmi26-data/an1"
NPZ = Path.home() / "casmi26-data/tierA/inputs/np_encoder.npz"
sys.path.insert(0, str(B0DIR))
sys.path.insert(0, str(HERE))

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
STATE = None


def delta(d):
    return sum(MASS[e] * n for e, n in d.items())


def init():
    global STATE
    import pandas as pd
    from rdkit import RDLogger
    from rdkit.Chem import AllChem
    RDLogger.DisableLog("rdApp.*")
    import inference_adapter as IA
    from runtime_assets import import_helpers, load_manifest, verify_assets
    import verify_development as V
    manifest = load_manifest(B0DIR / "asset-manifest.json", V.MANIFEST_HASH)
    paths = verify_assets(manifest, dict(pool=V2, models=CACHE / "baseline/assets/casmi26-v3-models", folds=CACHE / "baseline/fold-safe"))
    helpers = IA.Helpers(*import_helpers(paths, B0DIR / "local-work" / f"an1-{os.getpid()}"))
    pool = pd.read_parquet(V2 / "pool_meta.parquet", columns=["smiles", "mass", "formula", "src", "key"])
    split = pd.read_parquet(CACHE / "baseline/fold-safe/split.parquet")
    npkeys = set(split[split.fold == "np"].inchikey14)
    lib = np.flatnonzero((pool.src.to_numpy() == 1) & ~pool.key.isin(npkeys).to_numpy())
    fp = np.load(V2 / "pool_fp.npy", mmap_mode="r")
    fm = np.load(V2 / "pool_frag_mass.npy", mmap_mode="r")
    fo = np.load(V2 / "pool_frag_off.npy", mmap_mode="r")
    bits = np.load(V2 / "fp_bits.npy")
    rx = {op: [AllChem.ReactionFromSmarts(s) for s in smarts] for op, (_, smarts) in OPS.items()}
    from baseline_head import load_package
    package = load_package(B0DIR / "assets/baseline_heads.json", V.read(B0DIR / "head-assets.json")["assets"]["baseline_heads.json"])
    z = np.load(NPZ)
    STATE = dict(IA=IA, helpers=helpers, pool=pool, lib=lib, lib_mass=pool.mass.to_numpy(float)[lib], fp=fp, fm=fm, fo=fo,
                 bits=bits, rx=rx, package=package, z=z["z"], e=z["e"], nbits=manifest["encoder"]["output_bits"])


def generate(group, measured, base_ids):
    from rdkit import Chem
    S = STATE
    chem = S["helpers"].chem
    canon = S["helpers"].canonicalize
    zq = S["z"][group.start:group.start + group.singles].mean(axis=0)
    seen, prods = set(base_ids), []
    tally = {}
    # registered order: parent score (desc), then operation (registration order), then site
    queue = []
    for oi, (op, (d, _)) in enumerate(OPS.items()):
        dm = delta(d)
        cand = set()
        for m in measured:
            t = m - dm
            lo = np.searchsorted(S["lib_mass"], t - PPM * 1e-6 * m)
            hi = np.searchsorted(S["lib_mass"], t + PPM * 1e-6 * m, side="right")
            cand.update(range(int(lo), int(hi)))
        if not cand:
            continue
        idx = np.array(sorted(cand))
        pids = S["lib"][idx]
        f = np.unpackbits(np.asarray(S["fp"][pids]), axis=1)[:, :S["nbits"]].astype(np.float64)
        sc = f @ zq
        o = np.lexsort((pids, -sc))[:TOP_PARENTS]
        queue += [(-float(sc[k]), oi, int(pids[k]), op) for k in o]
    for _, _, p, op in sorted(queue):
        mol = Chem.MolFromSmiles(S["pool"].smiles.iloc[p])
        if mol is None:
            continue
        for r in S["rx"][op]:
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
                prods.append(dict(smiles=smi, identity=ident, formula=props[0], mass=props[1], op=op, parent=p))
                tally[op] = tally.get(op, 0) + 1
                if len(prods) >= CAP:
                    return prods, tally
    return prods, tally


def rank(group, base_pids, prods, truth, drop_truth):
    import pandas as pd
    S = S_ = STATE
    IA, helpers, pool = S["IA"], S["helpers"], S["pool"]
    chem, frag = helpers.chem, helpers.frag
    rows, fps, frags = [], [], []
    for p in base_pids:
        p = int(p)
        if drop_truth and helpers.canonicalize(pool.smiles.iloc[p]) == truth:
            continue
        rows.append((pool.smiles.iloc[p], float(pool.mass.iloc[p]), pool.formula.iloc[p]))
        fps.append(np.asarray(S_["fp"][p]))
        frags.append(np.asarray(S_["fm"][S_["fo"][p]:S_["fo"][p + 1]], np.float64))
    for d in prods:
        rec = chem.struct_record(d["smiles"], S["bits"])
        if rec is None:
            continue
        rows.append((d["smiles"], float(rec["mass"]), rec["formula"]))
        fps.append(rec["fp"])
        frags.append(np.asarray(frag.fragments_for_smiles(d["smiles"]), np.float64))
    if not rows:
        return 0.0, 0
    order = np.argsort([r[1] for r in rows], kind="stable")
    mp = pd.DataFrame([rows[i] for i in order], columns=["smiles", "mass", "formula"])
    off = np.r_[0, np.cumsum([len(frags[i]) for i in order])].astype(np.int64)
    assets = IA.CandidateAssets(mp, np.stack([fps[i] for i in order]),
                                np.concatenate([frags[i] for i in order]).astype(np.float32) if off[-1] else np.zeros(0, np.float32),
                                off, S["nbits"])
    keep = IA.mass_candidates
    IA.mass_candidates = lambda masses, observed: np.arange(len(masses), dtype=np.int64)
    try:
        ev = IA.build_evidence(group, S["z"], S["e"], assets, helpers)
    finally:
        IA.mass_candidates = keep
    from baseline_head import score_ensemble, stable_order
    s = score_ensemble(S["package"], ev.base8, ev.baseline)
    ids = list(ev.identities)
    o = [ids[k] for k in stable_order(s, ids)]
    rr = (1.0 / (o.index(truth) + 1) if truth in o and o.index(truth) < 25 else 0.0)
    return rr, len(ids)


def work(item):
    mid, group, base_pids, base_ids, truth = item
    measured = np.asarray(STATE["helpers"].chem.neutral_mass([r["precursor_mz"] for r in group.rows],
                                                              [r["adduct"] for r in group.rows]), float)
    measured = measured[np.isfinite(measured) & (measured > 0)]
    # arm (i) removes the truth from the base list, so generation de-duplicates against base minus truth
    prods, tally = generate(group, measured, [i for i in base_ids if i != truth])
    gen_hit = any(d["identity"] == truth for d in prods)
    c0, _ = rank(group, base_pids, [], truth, False)
    rr_i, n_i = rank(group, base_pids, prods, truth, True)
    rr_ii, n_ii = rank(group, base_pids, [p for p in prods if p["identity"] != truth], truth, False)  # truth already listed
    return dict(mid=mid, n_prod=len(prods), tally=tally, gen_hit=gen_hit, c0=c0, rr_i=rr_i, rr_ii=rr_ii,
                products=prods, n_i=n_i, n_ii=n_ii)


def main():
    t0 = time.time()
    import pandas as pd
    init()
    from inference_adapter import prepare_views
    lists = json.loads((T0 / "np_lists.json").read_text())
    frame = pd.read_parquet(T0 / "np_rows.parquet")
    frame["row_id"] = frame["row_id"].astype("int64")
    plan = prepare_views(frame, STATE["helpers"])
    zf = np.load(NPZ)
    assert [str(m) for m in zf["molecule_id"]] == [g.molecule_id for g in plan.groups]
    by = {g.molecule_id: g for g in plan.groups}
    items = [(mid, by[mid], L["pids"], L["identities"], L["truth"]) for mid, L in lists.items()]
    with ProcessPoolExecutor(max_workers=8, initializer=init) as ex:
        res = list(ex.map(work, items, chunksize=2))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "an1-private.json").write_text(json.dumps(res) + "\n")
    c0 = np.array([r["c0"] for r in res])
    ri, rii = np.array([r["rr_i"] for r in res]), np.array([r["rr_ii"] for r in res])
    d = rii - c0
    rng = np.random.default_rng(20261210)
    bi = np.array([ri[rng.integers(0, len(ri), len(ri))].mean() for _ in range(10000)])
    bd = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    recall = float(np.mean([r["gen_hit"] for r in res]))
    tally = {}
    for r in res:
        for k, v in r["tally"].items():
            tally[k] = tally.get(k, 0) + v
    hit_ops = {}
    for r in res:
        for p in r["products"]:
            if p["identity"] == lists[r["mid"]]["truth"]:
                hit_ops[p["op"]] = hit_ops.get(p["op"], 0) + 1
    out = dict(queries=len(res), C0_base_mrr=float(c0.mean()), C0_pass=abs(float(c0.mean()) - 0.5550056171279701) < 1e-12,
               generation_recall=recall, generation_hits=int(sum(r["gen_hit"] for r in res)),
               products_median=float(np.median([r["n_prod"] for r in res])), products_total=int(sum(r["n_prod"] for r in res)),
               products_by_op=tally, truth_hits_by_op=hit_ops,
               arm_i_truth_removed=dict(mrr=float(ri.mean()), ci95=[float(np.quantile(bi, .025)), float(np.quantile(bi, .975))],
                                        truth_in_top25=int((ri > 0).sum())),
               arm_ii_truth_present=dict(mrr=float(rii.mean()), diff=float(d.mean()),
                                         ci95=[float(np.quantile(bd, .025)), float(np.quantile(bd, .975))],
                                         improved=int((d > 0).sum()), worsened=int((d < 0).sum())),
               seconds=time.time() - t0)
    g1, g2 = recall >= 0.05, ri.mean() >= 0.02
    g3 = ri.mean() > abs(d.mean())
    out["rule"] = dict(G1_recall_ge_5pct=bool(g1), G2_armi_mrr_ge_0_02=bool(g2), G3_armi_gt_dilution=bool(g3),
                       probe=bool(g1 and g2 and g3 and out["C0_pass"]))
    (HERE / "an1-results.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
