"""Scoring of the step-0 replays (the 3x3 midpoint doublet on V2w) and of the V2w relaxation replay.

It compares:
- the original step 0 (stageD_level2w.json);
- the sign-test-only replay (stageD_level2w_verified.json);
- the rigorous replay (stageD_level2w_rigorous.json);
- the original relaxation check (stageD_level2b_w.json) and its rigorous replay (stageD_level2b_w_rigorous.json).

Intervals are printed rounded outward and upper bounds rounded up, so every printed number is still a valid bound.
usage: python3.11 stageD_level2w_replay_score.py
"""
import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = [("step 0 (old sign test, old basis bound)", "stageD_level2w.json"),
        ("replay: verified sign test only", "stageD_level2w_verified.json"),
        ("replay: verified sign test + rigorous basis bound", "stageD_level2w_rigorous.json")]


def outward(iv, places=10):
    q = Decimal(1).scaleb(-places)
    return f"[{Decimal(iv[0]).quantize(q, rounding=ROUND_FLOOR)}, {Decimal(iv[1]).quantize(q, rounding=ROUND_CEILING)}]"


def up(x, sig=2):
    e = Decimal(x).adjusted()
    return f"{Decimal(x).quantize(Decimal(1).scaleb(e - sig + 1), rounding=ROUND_CEILING):.{sig - 1}e}"


def up_places(x, places=6):
    return str(Decimal(x).quantize(Decimal(1).scaleb(-places), rounding=ROUND_CEILING))


D = {}
for name, f in RUNS:
    p = HERE / f
    if not p.exists():
        print(f"{name}: {f} not found")
        continue
    d = D[f] = json.load(open(p))
    cnt = d["counts"]
    margins = [c.get("margin", c["min_abs_eig"] / c["radius"]) for c in cnt]
    print(f"{name} ({f})")
    print(f"  counts N(5, 7, 6, 40, 79, mid) = {[c['count'] for c in cnt]}, all certified: {all(c['certified'] for c in cnt)}; "
          f"smallest margin {int(min(margins))} (rounded down); sign radius at sigma = 5: {up(cnt[0]['radius'])}")
    print(f"  dV {up(d['dV'])}, dW {up(d['dW'])}, eA {up(d['eA'])}")
    sec = d["parities"]["sectors"]
    print(f"  parities: one of each in [5, 7]: {d['parities']['one_of_each']}, lower line {d['parities']['lower']}, sectors certified: "
          f"{sec['even']['certified'] and sec['odd']['certified']}")
    print(f"  line half-widths (eta): {[e['eta'] for e in d['enclosures']]}")
    print(f"  centre error in {outward(d['centre_error'])}; split in {outward(d['split'])}; both away from zero: "
          f"{d['centre_error'][0] > 0 and d['split'][0] > 0}")
    print(f"  overlap bound sin(theta_max) <= {up_places(d['angle']['bound'])}; identification: {d['identification']}")
    if "replay" in d and "mass_checks" in d["replay"]:
        print(f"  reduced masses positive definite: {all(m['positive_definite'] for m in d['replay']['mass_checks'])} "
              f"({len(d['replay']['mass_checks'])} pencils)")
    if "replay" in d and "bases" in d["replay"]:
        for b in d["replay"]["bases"]:
            print(f"  rigorous basis ({b['kind']}, {b['m']} of {b['N']}): ||V^T V - I|| <= {up(b['orth'])}, evaluation rounding "
                  f"<= {up(b['eval_error'])}, residual <= {up(b['residual'])}, projector error {up(b['projector_error'])}, "
                  f"distance <= {up(b['dV'])}")
    print()

if "stageD_level2w.json" in D:
    base = D["stageD_level2w.json"]["lines"]
    for f in ("stageD_level2w_verified.json", "stageD_level2w_rigorous.json"):
        if f in D:
            diff = [abs(a - b) for a, b in zip(D[f]["lines"], base)]
            print(f"floating lines of {f} differ from step 0's by {[up(x) for x in diff]} (the pipeline reran; threaded "
                  f"sums are not bit-reproducible)")
    print()

for name, f in (("relaxation check (old)", "stageD_level2b_w.json"), ("relaxation check, rigorous replay", "stageD_level2b_w_rigorous.json")):
    p = HERE / f
    if not p.exists():
        print(f"{name}: {f} not found")
        continue
    d = json.load(open(p))
    X = d.get("relaxed", {})
    print(f"{name} ({f}): verdict: {d.get('verdict')}")
    if X:
        print(f"  at the relaxed point: identification {X['identification']}; line half-widths {[e['eta'] for e in X['enclosures']]}; "
              f"centre error in {outward(X['centre_error'])}; split in {outward(X['split'])}; sin(theta_max) <= "
              f"{up_places(X['angle']['bound'])}")
    if d.get("delta_centre"):
        print(f"  change in the centre error in {outward(d['delta_centre'], 9)} ({d['delta_centre_vs_threshold']} the threshold "
              f"1.48e-3); change in the split in {outward(d['delta_split'], 9)} ({d['delta_split_vs_threshold']} the threshold 1.42e-4)")
        print(f"  largest |change|: centre {up(max(abs(x) for x in d['delta_centre']))}, split {up(max(abs(x) for x in d['delta_split']))}")
