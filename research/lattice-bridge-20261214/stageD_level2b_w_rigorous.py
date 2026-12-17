"""Rigorous replay of the V2w relaxation check (Amendment 3: stageD_level2b.py on 2w, receipt stageD_level2b_w.json).

Two things change, and nothing else.
- The certificate at the relaxed point uses the rigorous sign test and basis bound of stageD_level2w_rigorous.py. That
  module is imported here, and it patches stageD_level2 on import.
- Gate 3's control is the rigorous replay of sweep step 0 (stageD_level2w_rigorous.json), in place of stageD_level2w.json.

The relaxation itself (gates 1 and 2: the stationary point and its box) is computed as before. It is not re-audited here.
usage: python3.11 stageD_level2b_w_rigorous.py OUT.json   (stageD_level2w_rigorous.json must be in this folder)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_level2w_rigorous as RG         # noqa: E402  (patches stageD_level2)
import stageD_level2b as L2B                 # noqa: E402


class _JsonShim:
    """json for stageD_level2b, with the saved step-0 control read from the rigorous replay."""

    def __getattr__(self, k):
        return getattr(json, k)

    @staticmethod
    def load(f, *a, **k):
        if str(getattr(f, "name", "")).endswith("stageD_level2w.json"):
            f.close()
            f = open(HERE / "stageD_level2w_rigorous.json")
        return json.load(f, *a, **k)


L2B.json = _JsonShim()

if __name__ == "__main__":
    out = sys.argv[1]
    L2B.main(out, "2w")
    R = json.load(open(out))
    old = json.load(open(HERE / "stageD_level2b_w.json"))
    R["replay"] = dict(of="stageD_level2b_w.json (Amendment 3)", sign_test="routeB_newchart.verified_inertia",
                       basis="rigorous residual route", control="stageD_level2w_rigorous.json", bases=RG.BASES,
                       mass_checks=list(RG.MASS.values()),
                       old={k: old.get(k) for k in ("delta_centre", "delta_split", "verdict")})
    json.dump(R, open(out, "w"), indent=1, default=float)
    print(f"replay: masses positive definite: {all(m['positive_definite'] for m in RG.MASS.values())} ({len(RG.MASS)} pencils); "
          f"delta c {R.get('delta_centre')!r} (before: {old.get('delta_centre')!r}); delta d {R.get('delta_split')!r} "
          f"(before: {old.get('delta_split')!r}); verdict: {R.get('verdict')}", flush=True)
