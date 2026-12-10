"""M5 (likely-fragment exact transport, confirmed on the sealed test set) as a submission scorer.

It imports the confirmed code unchanged (confirm_h3, likely_frag, tlb_arm, fgw_arm, fr_casmi) and scores with
confirm_h3.score_rec and the committed confirm-model.json (gamma = 0.5). Only the plumbing is new:
- `setup` lays out the directory tree the confirmed code expects, pointing at already-mounted assets (the B0 pool
  and upstream code) and this bundle's workbench files;
- `spectra_for` applies the registered spectrum rule to a molecule's selected rows ([M+H]+ and [M-H]- only, finite
  positive precursor, fpnet.prep_peaks);
- `rank` orders candidates by M5 distance (lower is better). Where M5 is undefined (no usable spectrum), it falls back
  to the given fallback scores (B0 in the notebook), and says so.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SUPPORTED = ("[M+H]+", "[M-H]-")
_CH = None
_COEF = None
DISTANCE_DECIMALS = 12
TIE_POLICY = 'm5-decimal12-b0-canonical-v1'


def setup(pool_dir, code_dir, workbench_dir, working):
    """Build WS/{cache/baseline/assets/casmi26-v2-pool, .../casmi26-v3-models/code/casmi, casmi/casmi} as symlinks,
    then import the confirmed modules. Returns the confirm_h3 module."""
    global _CH, _COEF
    ws = Path(working) / "m5-workspace"
    links = {ws / "cache/baseline/assets/casmi26-v2-pool": Path(pool_dir),
             ws / "cache/baseline/assets/casmi26-v3-models/code/casmi": Path(code_dir),
             ws / "casmi/casmi": Path(workbench_dir)}
    for link, target in links.items():
        link.parent.mkdir(parents=True, exist_ok=True)
        if not link.exists():
            link.symlink_to(target.resolve(), target_is_directory=True)
    os.environ["CASMI_WORKSPACE"] = str(ws)
    os.environ["CASMI_WORK_CONF"] = str(Path(working) / "m5-work")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    sys.path.insert(0, str(HERE))
    import confirm_h3 as C
    _CH = C
    _COEF = json.loads((HERE / "confirm-model.json").read_text())["coef"]
    assert C.GAMMA == 0.5
    return C


def spectra_for(rows):
    """The registered spectrum rule on already-selected rows (the frozen eight-per-ionisation-mode selection)."""
    prep = _CH.prep_peaks_fn()
    out = []
    for si, r in enumerate(rows):
        if r["adduct"] not in SUPPORTED or not np.isfinite(r["precursor_mz"]) or r["precursor_mz"] <= 0:
            continue
        pm, sq = prep(r["ms2_mzs"], r["ms2_normalized_intensities"], r["precursor_mz"])
        if len(pm):
            out.append(dict(source_index=si, mz=pm.astype(float).tolist(), sqrt_i=sq.astype(float).tolist(),
                            adduct=r["adduct"], precursor=float(r["precursor_mz"])))
    return out


def _init_worker(here, coefs):
    """Workers import the confirmed code themselves (spawned workers do not inherit module state)."""
    global _CH
    if str(here) not in sys.path:
        sys.path.insert(0, str(here))
    import confirm_h3 as C
    _CH = C
    C._init_score(coefs)


def _score(task):
    key, rec, model_index, out_dir = task
    _CH.score_rec((key, rec, model_index, out_dir))
    z = np.load(Path(out_dir) / f"{key}.npz")
    return key, z["S"], z["info"]


def score_all(records, workers=4, coefs=None, model_for=None):
    """records: {molecule_id: dict(pids=[...], spectra=[...])} -> {molecule_id: (S, info)}; S[:, 1] is M5.
    By default every record uses the committed confirmation model."""
    from multiprocessing import Pool
    coefs = [_COEF] if coefs is None else coefs
    model_for = model_for or (lambda key: 0)
    out_dir = tempfile.mkdtemp(prefix="m5-scores-")
    tasks = [(k, r, model_for(k), out_dir) for k, r in records.items()]
    res = {}
    with Pool(workers, initializer=_init_worker, initargs=(HERE, coefs)) as pool:
        for i, (k, S, info) in enumerate(pool.imap_unordered(_score, tasks)):
            res[k] = (S, info)
            if (i + 1) % 25 == 0 or i + 1 == len(tasks):
                print(f"M5 scored {i + 1}/{len(tasks)} molecules", flush=True)
    return res


def distance_keys(distances):
    """Fixed decimal grid for ranking only; raw distances are never overwritten.

    This is a total-order key, not a non-transitive pairwise isclose comparator.
    Perturbations straddling a grid boundary can still change the key. The policy
    is a numerical convention, not a measurement-uncertainty estimate.
    """
    return np.round(np.asarray(distances, dtype=np.float64), DISTANCE_DECIMALS)


def rank(S, fallback_scores=None, column=1, identities=None):
    """Ascending rounded M5 distance, descending B0, then canonical identity.

    Undefined M5 uses B0 and canonical identity exactly as the B0 exporter does.
    Legacy callers without identities retain index tie-breaking; deployment
    always supplies the unique canonical identities. Returns (order, fallback).
    """
    n = len(S)
    fb = np.zeros(n) if fallback_scores is None else np.asarray(fallback_scores, float)
    if fb.shape != (n,) or not np.isfinite(fb).all():
        raise ValueError('aligned finite fallback scores required')
    ids = np.arange(n) if identities is None else np.asarray(identities)
    if ids.shape != (n,) or (identities is not None and
            (any(not isinstance(k, str) or not k for k in identities) or len(set(identities)) != n)):
        raise ValueError('unique aligned canonical identities required')
    d = S[:, column]
    if n and np.isfinite(d).all():
        return np.lexsort((ids, -fb, distance_keys(d))), False
    return np.lexsort((ids, -fb)), True
