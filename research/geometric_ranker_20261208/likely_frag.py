"""H3, likely-fragment weighting: fragment features, fold-safe logistic fit, gates, the registered run and report.
Registered in docs/research/geometric-ranker-20261208/REGISTRATION-LIKELY-FRAGMENTS.md before this file was written.

Features of a non-root fragment f (declared in the registration, nothing else):
  [1 cut, 2 cuts] one-hot; cut-bond type counts [single acyclic, single in ring, double, aromatic, triple];
  cut atom-pair counts [C-C, C-N, C-O, C-S|C-P, hetero-hetero]; heavy-atom share and its square; contains N;
  contains O; neutral mass / molecule neutral mass; plus an intercept.
Label: the fragment's mass class matches some peak of the molecule's own spectra under the frozen legacy rule
  (tolerance max(0.01 Da, 15 ppm), the adduct's ion deltas, H shifts -2..2), as fragment_graph.match_mask.
Fit: minimise sum of log-losses + 0.5 * 1.0 * ||w without intercept||^2 (L-BFGS-B), separately per outer fold, on
  that fold's outer_stage/training_ids only (asserted disjoint from its external ids and from the reservation).
Weights: class A gets kappa_A proportional to (sum_{f in A, f != root} p(f))^gamma; the root keeps rho; gamma = 0 is
  uniform and reproduces M0 exactly. Score: tlb_arm.score at alpha = 0 (exact transport).
Usage: python likely_frag.py gates | fit | run [workers] [shard] [of] | report"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

import fgw_arm as G  # noqa: E402
import fr_casmi as R  # noqa: E402
import tlb_arm as T  # noqa: E402

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("CASMI_WORK_LF", Path.home() / "casmi26-data/work-lf"))
GAMMAS = [0.5, 1.0, 2.0]
LIB = [m["mass"] for m in json.loads((HERE / "fgw-loss-library.json").read_text())["losses"]]
NF = 17
_C = None


def _init():
    global _C
    _C = R.Candidates()


# ------------------------------------------------------------------ features and labels
def fragment_features(frags, bonds, smiles):
    """Feature matrix for the non-root fragments, their class index, the class masses, and the root class."""
    mol = _C.chem._rdkit()["Chem"].MolFromSmiles(smiles)
    n_heavy = mol.GetNumAtoms()
    btype, bpair = [], []
    for a, b in bonds:
        bd = mol.GetBondBetweenAtoms(int(a), int(b))
        t = str(bd.GetBondType())
        ring = bd.IsInRing()
        ti = {"SINGLE": 1 if ring else 0, "DOUBLE": 2, "AROMATIC": 3, "TRIPLE": 4}.get(t, 0)
        s = sorted([mol.GetAtomWithIdx(int(a)).GetSymbol(), mol.GetAtomWithIdx(int(b)).GetSymbol()])
        if s == ["C", "C"]:
            pi = 0
        elif s == ["C", "N"]:
            pi = 1
        elif s == ["C", "O"]:
            pi = 2
        elif s in (["C", "S"], ["C", "P"]):
            pi = 3
        elif "C" not in s:
            pi = 4
        else:
            pi = -1                                    # e.g. C-halogen: none of the declared pairs
        btype.append(ti); bpair.append(pi)
    rounded = np.array([f.rounded for f in frags])
    classes, inv = np.unique(rounded, return_inverse=True)
    root_mass = frags[0].mass
    X = np.zeros((len(frags) - 1, NF))
    for r, f in enumerate(frags[1:]):
        X[r, len(f.cuts) - 1] = 1.0
        for cidx in f.cuts:
            X[r, 2 + btype[cidx]] += 1
            if bpair[cidx] >= 0:
                X[r, 7 + bpair[cidx]] += 1
        share = len(f.atoms) / n_heavy
        comp = dict(f.composition)
        X[r, 12] = share; X[r, 13] = share * share
        X[r, 14] = float(comp.get("N", 0) > 0); X[r, 15] = float(comp.get("O", 0) > 0)
        X[r, 16] = f.mass / root_mass
    return X, inv[1:], classes, int(inv[0])


def class_explained(classes, spectra):
    """Legacy match rule, per class: some peak within max(0.01, 15 ppm) of class + delta + k H, k = -2..2."""
    hit = np.zeros(len(classes), bool)
    for s in spectra:
        mz = np.sort(np.asarray(s["mz"], float)); tol = np.maximum(.01, 15e-6 * mz)
        for d in _C.frag.ion_deltas(s["adduct"]):
            for k in range(-2, 3):
                ion = classes + d + k * _C.frag.H_MASS
                ix = np.searchsorted(mz, ion)
                for off in (0, -1):
                    j = np.clip(ix + off, 0, len(mz) - 1)
                    hit |= np.abs(mz[j] - ion) <= tol[j]
    return hit


def sigmoid(z):
    return 0.5 * (1 + np.tanh(0.5 * z))


def fit_logistic(X, y, penalty=1.0):
    Xb = np.hstack([X, np.ones((len(X), 1))])

    def f(w):
        z = Xb @ w
        ll = np.logaddexp(0, z) - y * z
        reg = 0.5 * penalty * np.dot(w[:-1], w[:-1])
        g = Xb.T @ (sigmoid(z) - y)
        g[:-1] += penalty * w[:-1]
        return ll.sum() + reg, g
    r = minimize(f, np.zeros(Xb.shape[1]), jac=True, method="L-BFGS-B", options=dict(maxiter=5000, gtol=1e-8))
    return r.x


def predict(w, X):
    return sigmoid(np.hstack([X, np.ones((len(X), 1))]) @ w)


def class_weights(p, inv, nclass, gamma):
    s = np.zeros(nclass); np.add.at(s, inv, p)
    if gamma == 0:
        return np.ones(nclass)
    return np.power(np.maximum(s, 1e-300), gamma)


def candidate_weighted(classes, root_class, deltas, cw):
    """As fgw_arm.candidate_object, but fragment classes share 1 - rho - nu in proportion to cw (alpha = 0 only)."""
    k = len(classes); sh = len(G.H_SHIFTS); A = len(deltas)
    H = np.full((k, k), G.CAP); np.fill_diagonal(H, 0.0)
    obj = G.candidate_object(classes, H, root_class, deltas, _C.frag.H_MASS)
    if np.all(cw == cw[0]):                      # uniform: exactly M0's arithmetic (fgw_arm.candidate_object)
        base = np.full(k * sh, (1 - G.RHO - G.NU) / (k * sh))
    else:
        base = np.repeat(cw / cw.sum() / sh, sh) * (1 - G.RHO - G.NU)
    base[root_class * sh + G.H_SHIFTS.index(0)] += G.RHO
    w = np.concatenate([base / A for _ in range(A)] + [[G.NU]])
    return G.SObject(obj.x, w, obj.C)


# ------------------------------------------------------------------ stage: training data and fit
def _truth_task(qi):
    groups = json.loads((R.WS / "cache/bits-v1/development/groups.json").read_text())
    g = groups[qi]
    key, pids, spectra = R.query_peaks(qi)
    if g["key"] not in g["candidates"] or not spectra:
        return qi, None
    pid = int(pids[g["candidates"].index(g["key"])])
    try:
        frags, bonds = _C.fragments(pid)
    except _C.fg.Refusal:
        return qi, None
    X, inv, classes, root = fragment_features(frags, bonds, _C.meta.iloc[pid].smiles)
    y = class_explained(classes, spectra)[inv].astype(float)
    return qi, (X, y)


def fit(workers=12):
    groups, ext, inner = R.load_cohort()
    import pandas as pd
    fresh = set(pd.read_csv(R.WS / "casmi/evidence/bit-holdout/reservation.csv").official_key)
    folds = [json.loads((R.WS / f"casmi/evidence/ranking-development-v2/fold-{k}.json").read_text()) for k in range(5)]
    data = {}
    with Pool(workers, initializer=_init) as pool:
        for qi, d in pool.imap_unordered(_truth_task, range(len(groups)), chunksize=4):
            if d is not None:
                data[qi] = d
    models = []
    for k in range(5):
        tr = folds[k]["outer_stage"]["training_ids"]
        assert not set(tr) & set(ext[k]), "fold fitting set overlaps its external set"
        assert not {groups[i]["key"] for i in tr} & fresh, "fold fitting set touches the reservation"
        ids = [i for i in tr if i in data]
        X = np.vstack([data[i][0] for i in ids]); y = np.concatenate([data[i][1] for i in ids])
        w = fit_logistic(X, y)
        aucs = []
        from scipy.stats import mannwhitneyu
        Xe = [data[i] for i in ext[k] if i in data]
        if Xe:
            pe = np.concatenate([predict(w, d[0]) for d in Xe]); ye = np.concatenate([d[1] for d in Xe])
            if 0 < ye.sum() < len(ye):
                u = mannwhitneyu(pe[ye == 1], pe[ye == 0]).statistic
                aucs = float(u / (ye.sum() * (len(ye) - ye.sum())))
        models.append(dict(fold=k, coef=w.tolist(), rows=int(len(y)), positives=int(y.sum()), molecules=len(ids),
                           external_auc=aucs))
        print(f"fold {k}: {len(ids)} molecules, {len(y)} fragments, {int(y.sum())} observed, external AUC {aucs}", flush=True)
    (HERE / "lf-models.json").write_text(json.dumps(dict(features=NF, penalty=1.0, models=models), indent=1) + "\n")


# ------------------------------------------------------------------ gates
def gates():
    global _C
    _C = R.Candidates()
    rng = np.random.default_rng(20261208)
    out = {}
    # 1 planted coefficients recovered (signs and order)
    X = rng.normal(size=(20000, NF)); wt = np.zeros(NF + 1); wt[[0, 3, 7, 12]] = [1.5, -1.0, 0.7, -2.0]; wt[-1] = -0.5
    y = (rng.random(20000) < sigmoid(np.hstack([X, np.ones((20000, 1))]) @ wt)).astype(float)
    w = fit_logistic(X, y)
    sel = [0, 3, 7, 12]
    signs = bool(np.all(np.sign(w[sel]) == np.sign(wt[sel])))
    order = bool(np.array_equal(np.argsort(np.abs(w[sel])), np.argsort(np.abs(wt[sel]))))
    nulls = float(np.max(np.abs(np.delete(w[:-1], sel))))
    out["planted_recovery"] = dict(signs=signs, order=order, max_null_coef=nulls, pass_=bool(signs and order and nulls < 0.1))
    # 2 gamma = 0 reproduces M0 bit for bit (synthetic objects through the same code paths)
    import g0f_mechanism as S
    S.rng = rng
    same = True
    for _ in range(10):
        f = S.synthetic_molecule()
        classes, H = G.class_hausdorff(f)
        root = int(np.flatnonzero(classes == f[0].rounded)[0])
        m0 = G.candidate_object(classes, np.where(np.eye(len(classes)) > 0, 0.0, G.CAP), root, [1.007276], _C.frag.H_MASS)
        cw = class_weights(rng.random(len(classes)), np.arange(len(classes)), len(classes), 0.0)
        g0 = candidate_weighted(classes, root, [1.007276], cw)
        q = S.spectrum_from(f, keep=0.8)
        if q is None:
            continue
        same &= bool(np.array_equal(m0.w, g0.w) and T.score(q, m0, 0.0) == T.score(q, g0, 0.0))
    out["gamma0_is_M0"] = dict(pass_=bool(same))
    # 3 fold disjointness (also asserted inside fit)
    groups, ext, inner = R.load_cohort()
    import pandas as pd
    fresh = set(pd.read_csv(R.WS / "casmi/evidence/bit-holdout/reservation.csv").official_key)
    folds = [json.loads((R.WS / f"casmi/evidence/ranking-development-v2/fold-{k}.json").read_text()) for k in range(5)]
    disj = all(not set(folds[k]["outer_stage"]["training_ids"]) & set(ext[k]) for k in range(5)) and \
        all(not {groups[i]["key"] for i in folds[k]["outer_stage"]["training_ids"]} & fresh for k in range(5))
    out["fold_disjoint"] = dict(pass_=bool(disj))
    # 4 determinism of the fit
    w2 = fit_logistic(X, y)
    out["deterministic_fit"] = dict(pass_=bool(np.array_equal(w, w2)))
    out["all_pass"] = all(v["pass_"] for v in out.values() if isinstance(v, dict))
    (HERE / "g0l-gates.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return out["all_pass"]


# ------------------------------------------------------------------ stage: scoring
_M = None


def _init_run():
    global _M
    _init()
    _M = [np.array(m["coef"]) for m in json.loads((HERE / "lf-models.json").read_text())["models"]]


def score_query(task):
    qi, precursors = task
    out = WORK / "queries" / f"{qi:04d}.npz"
    if out.exists():
        return qi
    key, pids, spectra = R.query_peaks(qi)
    n = len(pids)
    S = np.full((n, 1 + 5 * len(GAMMAS)), np.nan); info = np.zeros((n, 2), np.int64)
    if spectra:
        pre = {}
        for s in spectra:
            pre.setdefault(s["adduct"], []).append(precursors[s["row_id"]])
        adducts = sorted(pre)
        q = G.spectrum_object(spectra, {a: float(np.median(v)) for a, v in pre.items()}, LIB)
        deltas = [_C.frag.ion_deltas(a)[0] for a in adducts]
        if q is not None:
            for ci, pid in enumerate(pids):
                try:
                    frags, bonds = _C.fragments(int(pid))
                    X, inv, classes, root = fragment_features(frags, bonds, _C.meta.iloc[int(pid)].smiles)
                    refused = 0
                except _C.fg.Refusal:
                    classes = np.unique(np.round(_C.masses(int(pid)), 3)); root = int(np.argmax(classes))
                    X, inv, refused = None, None, 1
                cols = [candidate_weighted(classes, root, deltas, np.ones(len(classes)))]
                for k in range(5):
                    p = predict(_M[k], X) if X is not None else None
                    for gmm in GAMMAS:
                        cw = class_weights(p, inv, len(classes), gmm) if p is not None else np.ones(len(classes))
                        cols.append(candidate_weighted(classes, root, deltas, cw))
                D = T.feature_dist(q, cols[0])
                S[ci] = [float(T.ot.emd2(q.w, c.w, D, numItermax=10_000_000)) for c in cols]
                info[ci] = (len(classes), refused)
    np.savez(out, S=S, info=info, n_spectra=len(spectra))
    return qi


def run(workers=12, shard=0, of=1):
    groups, ext, inner = R.load_cohort()
    (WORK / "queries").mkdir(parents=True, exist_ok=True)
    mine = [qi for qi in range(len(groups)) if qi % of == shard and not (WORK / "queries" / f"{qi:04d}.npz").exists()]
    print(f"shard {shard}/{of}: {len(mine)} queries to score", flush=True)
    rows = [s["row_id"] for qi in mine for s in R.query_peaks(qi)[2]]
    pre = R.precursor_table(rows); t0 = time.time()
    todo = [(qi, {r: pre[r] for r in [s["row_id"] for s in R.query_peaks(qi)[2]]}) for qi in mine]
    with Pool(workers, initializer=_init_run) as pool:
        for k, qi in enumerate(pool.imap_unordered(score_query, todo)):
            if (k + 1) % 50 == 0:
                print(f"{k + 1}/{len(todo)} queries, {time.time() - t0:.0f} s", flush=True)
    print("scored", flush=True)


def report():
    groups, ext, inner = R.load_cohort()
    Z = {qi: np.load(WORK / "queries" / f"{qi:04d}.npz", allow_pickle=False) for qi in range(len(groups))}
    truth = {qi: (g["candidates"].index(g["key"]) if g["key"] in g["candidates"] else None) for qi, g in enumerate(groups)}
    col = lambda k, gi: 1 + 5 * 0 + k * len(GAMMAS) + gi  # noqa: E731

    def rr(qi, c, idx=None):
        S = Z[qi]["S"][:, c]; t = truth[qi]
        if idx is not None:
            S = S[idx]; t = int(np.flatnonzero(idx == t)[0]) if t is not None and t in idx else None
        return R.rr(S, t) if np.isfinite(S).all() else 0.0
    out = dict(folds=[]); r0, rs = [], []
    for k in range(5):
        mtr = {g: float(np.mean([rr(i, col(k, gi)) for i in inner[k]])) for gi, g in enumerate(GAMMAS)}
        gstar = max(GAMMAS, key=lambda g: (mtr[g], -g)); c = col(k, GAMMAS.index(gstar))
        out["folds"].append(dict(fold=k, inner_mrr=mtr, gamma_star=gstar, outer_mrr_M0=float(np.mean([rr(i, 0) for i in ext[k]])),
                                 outer_mrr_M5=float(np.mean([rr(i, c) for i in ext[k]]))))
        for i in ext[k]:
            r0.append(rr(i, 0)); rs.append(rr(i, c))
    r0, rs = np.array(r0), np.array(rs); d = rs - r0
    rng = np.random.default_rng(R.SEED)
    boots = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(10000)])
    lower = float(np.quantile(boots, 0.025))
    out["pooled"] = dict(n=len(d), mrr_M0=float(r0.mean()), mrr_M5=float(rs.mean()), diff=float(d.mean()), one_sided_975_lower=lower,
                         improved=int((d > 0).sum()), worsened=int((d < 0).sum()), tied=int((d == 0).sum()))
    out["H3_supported"] = bool(lower > 0 and out["pooled"]["improved"] > out["pooled"]["worsened"])
    s0, ss = [], []
    for k in range(5):
        c = col(k, GAMMAS.index(out["folds"][k]["gamma_star"]))
        for i in ext[k]:
            t = truth[i]
            if t is None or not np.isfinite(Z[i]["S"]).all():
                s0.append(0.0); ss.append(0.0); continue
            size = Z[i]["info"][:, 0]; idx = np.flatnonzero(np.abs(size - size[t]) <= 0.1 * max(size[t], 1))
            s0.append(rr(i, 0, idx)); ss.append(rr(i, c, idx))
    out["size_matched"] = dict(mrr_M0=float(np.mean(s0)), mrr_M5=float(np.mean(ss)))
    models = json.loads((HERE / "lf-models.json").read_text())["models"]
    out["external_auc"] = [m["external_auc"] for m in models]
    out["degenerate"] = dict(refused=int(sum(Z[q]["info"][:, 1].sum() for q in Z)),
                             queries_without_spectra=int(sum(1 for q in Z if int(Z[q]["n_spectra"]) == 0)))
    out["code_sha256"] = {p: R.sha(HERE / p) for p in ("likely_frag.py", "fgw_arm.py", "tlb_arm.py", "fr_casmi.py")}
    (HERE / os.environ.get("CASMI_LF_RESULT", "lf-result.json")).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "folds"}, indent=1))
    for f in out["folds"]:
        print(f["fold"], "gamma*", f["gamma_star"], "outer M0 %.4f M5 %.4f" % (f["outer_mrr_M0"], f["outer_mrr_M5"]))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "gates"
    if cmd == "gates":
        sys.exit(0 if gates() else 1)
    elif cmd == "fit":
        fit(int(sys.argv[2]) if len(sys.argv) > 2 else 12)
    elif cmd == "run":
        a = sys.argv[2:] + [None] * 3
        run(int(a[0] or 12), int(a[1] or 0), int(a[2] or 1))
    elif cmd == "report":
        report()
