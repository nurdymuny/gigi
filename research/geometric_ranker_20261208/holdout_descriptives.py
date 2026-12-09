"""Label-blind, score-free descriptives of the confirmation inputs (HOLDOUT-DESCRIPTIVES-PLAN.md).

Reads only <WORK>/<label>/inputs.json and peak-overlap-audit.json. It never uses a query's key against its candidate
list, and it never computes a score. Run only after the holdout inputs are pinned (confirm_h3.py pin inputs).
usage: python holdout_descriptives.py
"""
import json
import sys

import numpy as np

import confirm_h3 as C

FIELDS_USED = ("spectra", "candidates")   # the only per-query fields read; candidates only through len()


def q(a):
    a = np.asarray(a, float)
    if not len(a):
        return None
    return dict(median=float(np.median(a)), q1=float(np.quantile(a, .25)), q3=float(np.quantile(a, .75)), max=float(a.max()))


def describe(label):
    recs = json.loads((C.WORK / label / "inputs.json").read_text())
    n_sp, peaks, adducts, prec, top5, ncand = [], [], [], [], [], []
    for rec in recs.values():
        sp = rec["spectra"]
        n_sp.append(len(sp))
        ncand.append(len(rec["candidates"]))
        for s in sp:
            w = np.asarray(s["sqrt_i"], float)
            peaks.append(len(w)); adducts.append(s["adduct"]); prec.append(s["precursor"])
            top5.append(float(np.sort(w)[::-1][:5].sum() / w.sum()) if w.sum() > 0 else np.nan)
    ncand = np.array(ncand)
    audit = json.loads((C.WORK / label / "peak-overlap-audit.json").read_text()) \
        if (C.WORK / label / "peak-overlap-audit.json").exists() else None
    return dict(
        queries=len(recs), queries_with_spectrum=int(sum(1 for x in n_sp if x)),
        spectra_per_query=q(n_sp), peaks_per_spectrum=q(peaks),
        adducts={a: int(adducts.count(a)) for a in sorted(set(adducts))},
        precursor_mz=q(prec), top5_weight_share=q([x for x in top5 if np.isfinite(x)]),
        candidates_per_query=q(ncand), share_over_25_candidates=float((ncand > 25).mean()),
        queries_without_candidates=int((ncand == 0).sum()), peak_overlap_audit=audit)


if __name__ == "__main__":
    C.check_pin("model")
    C.check_pin("inputs")
    out = dict(rule="label-blind and score-free; see HOLDOUT-DESCRIPTIVES-PLAN.md",
               development=describe("dev"), test=describe("holdout"))
    (C.HERE / "holdout-descriptives.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    sys.exit(0)
