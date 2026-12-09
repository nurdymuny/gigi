"""Riemannian arm on the opened CASMI development cohort: adapter, parity gate (G0-R7) and the registered run.

Registered in docs/research/geometric-ranker-20261208/REGISTRATION-RIEMANNIAN.md before any data was read.
Inputs (paths via environment, never committed):
  CASMI_WORKSPACE  restored prepared workspace (verified against the private release manifest)
  CASMI_RAW        directory holding the competition's train.parquet (precursor m/z by source row only)
Sources used, all from the workspace:
  cache/bits-v1/development/groups.json          query order, candidate keys and pool ids (truth = key match)
  casmi/evidence/bit-holdout/reservation.csv     sealed reservation: exclusion list only
  casmi/evidence/fold-holdout/cohort.csv         opened cohort
  casmi/evidence/ranking-development-v2/fold-k   outer external ids and inner training ids
  gigi/research/fragment_f3_20261207/cache/full/queries/qqqq.jsonl.gz  prepared peaks (header) and strata
  cache/baseline/assets/casmi26-v2-pool          candidate SMILES and cached fragment masses
  cache/baseline/assets/casmi26-v3-models/code/casmi  upstream chem/frag (ion deltas, H mass, mol_graph)
  casmi/casmi/fragment_graph.py                   enumerate_fragments, valid_loss, match_mask
Clarification recorded before scoring (not in the registration's text): a query whose spectra carry more than one
adduct gets candidate ion masses and a root for each adduct present, with equal shares of the weight.
Usage:  python fr_casmi.py parity | python fr_casmi.py run [workers] [shard] [of] | python fr_casmi.py report"""
import gzip
import hashlib
import json
import os
import sys
import time
import types
import importlib
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import fr_arm as F  # noqa: E402

HERE = Path(__file__).resolve().parent
WS = Path(os.environ.get("CASMI_WORKSPACE", Path.home() / "casmi26-data/workspace"))
RAW = Path(os.environ.get("CASMI_RAW", Path.home() / "casmi26-data/raw"))
WORK = Path(os.environ.get("CASMI_WORK", Path.home() / "casmi26-data/work-fr"))
F3 = WS / "gigi/research/fragment_f3_20261207/cache/full/queries"
POOL = WS / "cache/baseline/assets/casmi26-v2-pool"
UP = WS / "cache/baseline/assets/casmi26-v3-models/code/casmi"
BETAS = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9]
RHO = 0.1
SEED = 20261208


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _numba_stand_in():
    """numba cannot be built on this Intel macOS host. The upstream frag.py only decorates plain Python with @njit;
    run the same functions uncompiled. G0-R7 checks the results against the cached fragment masses exactly."""
    try:
        import numba  # noqa: F401
        return "numba"
    except ImportError:
        nb = types.ModuleType("numba")

        def njit(*args, **kwargs):
            if len(args) == 1 and callable(args[0]) and not kwargs:
                return args[0]
            return lambda f: f
        nb.njit = njit; nb.jit = njit; nb.prange = range
        sys.modules["numba"] = nb
        return "stand-in (uncompiled)"


NUMBA = _numba_stand_in()


def upstream():
    pkg = types.ModuleType("public_casmi"); pkg.__path__ = [str(UP)]; sys.modules["public_casmi"] = pkg
    chem = importlib.import_module("public_casmi.chem"); frag = importlib.import_module("public_casmi.frag")
    sys.path.insert(0, str(WS / "casmi"))
    fg = importlib.import_module("casmi.fragment_graph")
    return chem, frag, fg


def load_cohort():
    import pandas as pd
    groups = json.loads((WS / "cache/bits-v1/development/groups.json").read_text())
    fresh = set(pd.read_csv(WS / "casmi/evidence/bit-holdout/reservation.csv").official_key)
    cohort = set(pd.read_csv(WS / "casmi/evidence/fold-holdout/cohort.csv").official_key)
    keys = {g["key"] for g in groups}
    if keys & fresh or not keys <= cohort:
        raise SystemExit("REFUSED: development keys overlap the sealed reservation or leave the opened cohort")
    folds = [json.loads((WS / f"casmi/evidence/ranking-development-v2/fold-{k}.json").read_text()) for k in range(5)]
    ext = [f["outer_stage"]["external_ids"] for f in folds]
    inner = [f["inner_stage"]["training_ids"] for f in folds]
    allx = sorted(i for e in ext for i in e)
    if allx != list(range(len(groups))):
        raise SystemExit("outer folds do not partition the cohort")
    return groups, ext, inner


def query_peaks(qi):
    """Prepared peaks of the query's common spectra (header of the F3 trace), with adduct and source row."""
    with gzip.open(F3 / f"{qi:04d}.jsonl.gz", "rt", encoding="utf-8") as s:
        h = json.loads(next(s))
    spectra = {r["source_index"]: r for r in h["spectra"]}
    out = []
    for si, st, rid in zip(h["source_indices"], h["strata"], h["row_ids"]):
        r = spectra[si]
        # The F3 header's "intensity" is the relative intensity I (build_bank.py: pi = sqrt*sqrt), not sqrt(I).
        # Corrected 9 December 2026: earlier runs read it as sqrt(I), so their peak weights were proportional to I.
        out.append(dict(mz=np.asarray(r["mz"], float), sqrt_i=np.sqrt(np.asarray(r["intensity"], float)),
                        adduct=st[0], row_id=int(rid)))
    return h["key"], h["pids"], out


def precursor_table(row_ids):
    """Precursor m/z for the requested source rows of train.parquet, reading only that column."""
    import pyarrow.parquet as pq
    want = np.array(sorted(set(row_ids)), dtype=np.int64)
    out, off = {}, 0
    pf = pq.ParquetFile(RAW / "train.parquet")
    for batch in pf.iter_batches(batch_size=262144, columns=["precursor_mz"]):
        n = batch.num_rows
        lo, hi = np.searchsorted(want, off), np.searchsorted(want, off + n)
        if hi > lo:
            col = batch.column(0).to_numpy(zero_copy_only=False)
            for r in want[lo:hi]:
                out[int(r)] = float(col[r - off])
        off += n
    return out


class Candidates:
    def __init__(self):
        import pandas as pd
        self.meta = pd.read_parquet(POOL / "pool_meta.parquet")
        self.mass = np.load(POOL / "pool_frag_mass.npy", mmap_mode="r")
        self.off = np.load(POOL / "pool_frag_off.npy", mmap_mode="r")
        self.chem, self.frag, self.fg = upstream()

    def masses(self, pid):
        return np.asarray(self.mass[self.off[pid]:self.off[pid + 1]], float)

    def fragments(self, pid):
        return self.fg.enumerate_fragments(self.meta.iloc[pid].smiles, self.chem, self.frag)

    @staticmethod
    def edges(frags, bonds, fg, h_mass):
        """Parent->child links of fragment_graph.valid_loss (shifts 0), found through the cut index."""
        by_cuts = {}
        for i, f in enumerate(frags):
            by_cuts.setdefault(f.cuts, []).append(i)
        out = []
        for j, c in enumerate(frags):
            if not c.cuts:
                continue
            parent_cuts = [tuple(x for x in c.cuts if x != drop) for drop in c.cuts]
            for pc in set(parent_cuts):
                for i in by_cuts.get(pc, ()):
                    if fg.valid_loss(frags[i], c, 0, 0, bonds, h_mass):
                        out.append((i, j))
        return out

    def object(self, pid, adducts):
        h = self.frag.H_MASS
        neutral = self.masses(pid)
        try:
            frags, bonds = self.fragments(pid)
            e = self.edges(frags, bonds, self.fg, h)
            losses = np.array([frags[i].mass - frags[j].mass for i, j in e], float)
            root_neutral = frags[0].mass
            refused = None
        except self.fg.Refusal as exc:
            losses, root_neutral, refused = np.zeros(0), None, str(exc)
        if root_neutral is None:
            root_neutral = float(neutral.max()) if len(neutral) else 0.0
        ions, iw, roots, rw = [], [], [], []
        share = 1.0 / len(adducts)
        for ad in adducts:
            deltas = self.frag.ion_deltas(ad)
            for d in deltas:
                for k in range(-2, 3):
                    ions.append(neutral + d + k * h); iw.append(np.full(len(neutral), share / (len(deltas) * 5)))
            roots.append(root_neutral + deltas[0]); rw.append(share)
        x = np.concatenate(ions) if ions else np.zeros(0)
        w = np.concatenate(iw) if iw else np.zeros(0)
        P = F.Mixture.make(np.concatenate([x, roots]),
                           np.concatenate([(1 - RHO) * w / max(w.sum(), 1e-300), RHO * np.array(rw) / sum(rw)]), F.TAU)
        D = F.Mixture.make(losses, np.ones(len(losses)), np.sqrt(2) * F.TAU) if len(losses) else None
        return P, D, dict(edges=int(len(losses)), refused=refused, catalogue=int(len(neutral)))


def spectrum_mixtures(spectra, precursors):
    """P_q and D_q (fr_arm.spectrum_object semantics) for possibly several adducts; precursor node per adduct."""
    xs, ws, pre = [], [], {}
    usable = [s for s in spectra if len(s["mz"]) and s["sqrt_i"].sum() > 0]
    for s in usable:
        xs.append(s["mz"]); ws.append((1 - RHO) * s["sqrt_i"] / s["sqrt_i"].sum() / len(usable))
        pre.setdefault(s["adduct"], []).append(precursors[s["row_id"]])
    if not usable:
        return None, None, []
    adducts = sorted(pre)
    px = np.array([float(np.median(pre[a])) for a in adducts])
    pw = np.full(len(adducts), RHO / len(adducts))
    x = np.concatenate(xs + [px]); w = np.concatenate(ws + [pw])
    P = F.Mixture.make(x, w, F.TAU)
    i, j = np.triu_indices(len(x), 1)
    d = np.abs(x[i] - x[j]); keep = d > 0
    D = F.Mixture.make(d[keep], (w[i] * w[j])[keep], np.sqrt(2) * F.TAU) if keep.sum() else None
    return P, D, adducts


# ---------------------------------------------------------------- G0-R7 parity
def parity():
    groups, ext, inner = load_cohort()
    C = Candidates()
    rng = np.random.default_rng(SEED)
    rep = dict(ion_mask_pairs=0, ion_mask_mismatch=0, mass_pids=0, mass_mismatch=0, edge_graphs=0,
               edge_mismatch=0, peak_queries=0, peak_mismatch=0)
    # 1. ion-mass construction reproduces the frozen legacy match rule on 1,000 random (query, candidate) pairs
    qs = rng.choice(len(groups), 1000)
    for qi in qs:
        key, pids, spectra = query_peaks(int(qi))
        if not spectra or not pids:
            continue
        pid = int(pids[rng.integers(len(pids))])
        m = np.sort(C.masses(pid))
        for s in spectra:
            ref = C.fg.match_mask(m, s["mz"], C.frag.ion_deltas(s["adduct"]), C.frag.H_MASS)
            ions = np.sort(np.concatenate([m + d + k * C.frag.H_MASS for d in C.frag.ion_deltas(s["adduct"]) for k in range(-2, 3)]))
            tol = np.maximum(.01, 15e-6 * s["mz"])
            ix = np.searchsorted(ions, s["mz"])
            near = np.minimum(np.abs(ions[np.clip(ix, 0, len(ions) - 1)] - s["mz"]),
                              np.abs(ions[np.clip(ix - 1, 0, len(ions) - 1)] - s["mz"])) if len(ions) else np.full(len(s["mz"]), np.inf)
            mine = near <= tol
            rep["ion_mask_pairs"] += 1; rep["ion_mask_mismatch"] += int(not np.array_equal(mine, ref))
    # 2. cached masses equal the enumerated fragments' rounded masses; 3. indexed edges equal brute-force valid_loss
    pids = rng.choice(sorted({p for g in groups for p in g["pids"]}), 200, replace=False)
    for pid in pids:
        try:
            frags, bonds = C.fragments(int(pid))
        except C.fg.Refusal:
            continue
        rep["mass_pids"] += 1
        cached = np.sort(np.asarray(C.mass[C.off[int(pid)]:C.off[int(pid) + 1]]))      # stored float32, as in F0
        rep["mass_mismatch"] += int(not np.array_equal(C.fg.unique_masses(frags).astype(cached.dtype), cached))
        fast = set(C.edges(frags, bonds, C.fg, C.frag.H_MASS))
        if len(frags) <= 1500:
            brute = {(i, j) for i in range(len(frags)) for j in range(len(frags))
                     if i != j and C.fg.valid_loss(frags[i], frags[j], 0, 0, bonds, C.frag.H_MASS)}
            rep["edge_graphs"] += 1; rep["edge_mismatch"] += int(fast != brute)
    # 4. prepared peaks equal the layered study's tensor-bank peaks (first candidate block) on 100 queries
    TB = WS / "gigi/research/layered_geometry_ranker_20261208/local-work/tensor-bank-v2/queries"
    for qi in rng.choice(len(groups), 100, replace=False):
        key, pids, spectra = query_peaks(int(qi))
        if not (TB / f"{int(qi):04d}.npz").exists() or not spectra:
            continue
        z = np.load(TB / f"{int(qi):04d}.npz", allow_pickle=False)
        a, b = z["peak_offsets"][0], z["peak_offsets"][1]
        bank = np.sort(np.round(z["peak_x"][a:b, 1] * 1000, 6))
        mine = np.sort(np.round(np.concatenate([s["mz"] for s in spectra]), 6))
        rep["peak_queries"] += 1; rep["peak_mismatch"] += int(not np.array_equal(bank, mine))
    rep["numba"] = NUMBA
    rep["pass"] = all(rep[k] == 0 for k in ("ion_mask_mismatch", "mass_mismatch", "edge_mismatch", "peak_mismatch")) \
        and min(rep["ion_mask_pairs"], rep["mass_pids"], rep["edge_graphs"], rep["peak_queries"]) > 0
    rep["inputs"] = {p: sha(WS / p) for p in ["cache/bits-v1/development/groups.json", "casmi/evidence/bit-holdout/reservation.csv",
                                              "casmi/evidence/fold-holdout/cohort.csv", "cache/baseline/assets/casmi26-v2-pool/pool_frag_off.npy",
                                              "cache/baseline/assets/casmi26-v3-models/code/casmi/frag.py", "casmi/casmi/fragment_graph.py"]}
    (HERE / "g0r7-parity.json").write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rep.items() if k != "inputs"}, indent=1))
    return rep["pass"]


# ---------------------------------------------------------------- the run
_C = None


def _init():
    global _C
    _C = Candidates()


def score_query(task):
    qi, precursors = task
    out = WORK / "queries" / f"{qi:04d}.npz"
    if out.exists():
        return qi
    key, pids, spectra = query_peaks(qi)
    P, D, adducts = spectrum_mixtures(spectra, precursors) if spectra else (None, None, [])
    n = len(pids)
    dP = np.full(n, np.nan); dD = np.full(n, np.nan); info = np.zeros((n, 3), np.int64)
    if P is not None:
        LP = F.Lattice(P); LD = F.Lattice(D) if D is not None else None
        for ci, pid in enumerate(pids):
            Pc, Dc, meta = _C.object(int(pid), adducts)
            dP[ci] = F.d_fr_lat(LP, F.Lattice(Pc))
            dD[ci] = F.d_fr_lat(LD, F.Lattice(Dc)) if (LD is not None and Dc is not None) else np.pi
            info[ci] = (meta["catalogue"], meta["edges"], int(meta["refused"] is not None))
    np.savez(out, dP=dP, dD=dD, info=info, n_spectra=len(spectra), adducts=np.array(adducts, dtype="U16"))
    return qi


def run(workers=12, shard=0, of=1):
    """Score queries with index % of == shard (default: all). Existing per-query files are skipped, so shards can
    run on several machines and the WORK/queries folders be merged before `report`."""
    groups, ext, inner = load_cohort()
    (WORK / "queries").mkdir(parents=True, exist_ok=True)
    rows = []
    mine = [qi for qi in range(len(groups)) if qi % of == shard and not (WORK / "queries" / f"{qi:04d}.npz").exists()]
    print(f"shard {shard}/{of}: {len(mine)} queries to score", flush=True)
    for qi in mine:
        _, _, sp = query_peaks(qi)
        rows += [s["row_id"] for s in sp]
    t0 = time.time()
    pre = precursor_table(rows)
    print(f"precursors for {len(pre)} source rows in {time.time() - t0:.0f} s", flush=True)
    todo = [(qi, {r: pre[r] for r in [s["row_id"] for s in query_peaks(qi)[2]]}) for qi in mine]
    with Pool(workers, initializer=_init) as pool:
        for k, qi in enumerate(pool.imap_unordered(score_query, todo)):
            if (k + 1) % 50 == 0:
                print(f"{k + 1}/{len(todo)} queries, {time.time() - t0:.0f} s", flush=True)
    print("scored", flush=True)


def rr(scores, truth):
    """Reciprocal rank at 25 with mean rank for ties (lower distance is better)."""
    if truth is None or not np.isfinite(scores[truth]):
        return 0.0
    s = scores[truth]
    better = np.sum(scores < s); ties = np.sum(scores == s) - 1
    rank = 1 + better + ties / 2.0
    return 1.0 / rank if rank <= 25 else 0.0


def report():
    groups, ext, inner = load_cohort()
    R = {}
    for qi, g in enumerate(groups):
        z = np.load(WORK / "queries" / f"{qi:04d}.npz", allow_pickle=False)
        truth = g["candidates"].index(g["key"]) if g["key"] in g["candidates"] else None
        dP, dD = z["dP"], z["dD"]
        R[qi] = dict(truth=truth, rr={b: rr(np.sqrt((1 - b) * dP ** 2 + b * dD ** 2) if np.isfinite(dP).all() else np.full(len(dP), np.nan), truth)
                                      for b in BETAS},
                     info=z["info"], n_spectra=int(z["n_spectra"]), dP=dP)
    out = dict(folds=[])
    rr0, rrs = [], []
    for k in range(5):
        tr = inner[k]
        mrr_tr = {b: float(np.mean([R[i]["rr"][b] for i in tr])) for b in BETAS}
        bstar = max(BETAS[1:], key=lambda b: (mrr_tr[b], -b))
        ex = ext[k]
        out["folds"].append(dict(fold=k, inner_mrr=mrr_tr, beta_star=bstar,
                                 outer_mrr={b: float(np.mean([R[i]["rr"][b] for i in ex])) for b in BETAS},
                                 outer_mrr_beta0=float(np.mean([R[i]["rr"][0.0] for i in ex])),
                                 outer_mrr_beta_star=float(np.mean([R[i]["rr"][bstar] for i in ex]))))
        for i in ex:
            rr0.append(R[i]["rr"][0.0]); rrs.append(R[i]["rr"][bstar])
    rr0, rrs = np.array(rr0), np.array(rrs)
    diff = rrs - rr0
    rng = np.random.default_rng(SEED)
    boots = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(10000)])
    lower = float(np.quantile(boots, 0.025))
    out["pooled"] = dict(n=len(diff), mrr_beta0=float(rr0.mean()), mrr_beta_star=float(rrs.mean()), diff=float(diff.mean()),
                         one_sided_975_lower=lower, improved=int((diff > 0).sum()), worsened=int((diff < 0).sum()),
                         tied=int((diff == 0).sum()))
    out["H2_supported"] = bool(lower > 0 and out["pooled"]["improved"] > out["pooled"]["worsened"])
    # size-bias control: within-query Spearman(score at beta0, catalogue size); size-matched MRR
    from scipy.stats import spearmanr
    rhos = []
    for qi, g in enumerate(groups):
        info, dP = R[qi]["info"], R[qi]["dP"]
        if np.isfinite(dP).all() and len(dP) > 2 and np.ptp(info[:, 0]) > 0:
            rhos.append(spearmanr(dP, info[:, 0]).statistic)
    out["size_bias"] = dict(median_spearman_beta0_vs_catalogue=float(np.nanmedian(rhos)), queries=len(rhos))
    sm0, sms = [], []
    for k in range(5):
        bstar = out["folds"][k]["beta_star"]
        for i in ext[k]:
            g, t = groups[i], R[i]["truth"]
            z = np.load(WORK / "queries" / f"{i:04d}.npz", allow_pickle=False)
            if t is None or not np.isfinite(z["dP"]).all():
                sm0.append(0.0); sms.append(0.0); continue
            size = z["info"][:, 0]; keep = np.abs(size - size[t]) <= 0.1 * max(size[t], 1)
            idx = np.flatnonzero(keep); tt = int(np.flatnonzero(idx == t)[0])
            for b, acc in ((0.0, sm0), (bstar, sms)):
                sc = np.sqrt((1 - b) * z["dP"][idx] ** 2 + b * z["dD"][idx] ** 2)
                acc.append(rr(sc, tt))
    out["size_matched"] = dict(mrr_beta0=float(np.mean(sm0)), mrr_beta_star=float(np.mean(sms)))
    deg = np.array([R[q]["info"][:, 2].sum() for q in R]); noedge = np.array([(R[q]["info"][:, 1] == 0).sum() for q in R])
    out["degenerate"] = dict(refused_candidates=int(deg.sum()), candidates_without_edges=int(noedge.sum()),
                             queries_without_spectra=int(sum(1 for q in R if R[q]["n_spectra"] == 0)),
                             queries_without_truth=int(sum(1 for q in R if R[q]["truth"] is None)))
    out["code_sha256"] = {p: sha(HERE / p) for p in ("fr_arm.py", "fr_casmi.py")}
    (HERE / "fr-casmi-result.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "folds"}, indent=1))
    for f in out["folds"]:
        print(f["fold"], "beta*", f["beta_star"], "outer MRR beta0 %.4f beta* %.4f" % (f["outer_mrr_beta0"], f["outer_mrr_beta_star"]))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "parity"
    if cmd == "parity":
        sys.exit(0 if parity() else 1)
    elif cmd == "run":
        a = sys.argv[2:] + [None] * 3
        run(int(a[0] or 12), int(a[1] or 0), int(a[2] or 1))
    elif cmd == "report":
        report()
