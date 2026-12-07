"""Summarise e02_locus.json with explicit definitions (replaces the run's own 'sector12_first' field, which counted
rays that reach no instability as failures). Writes e02_summary.json."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    d = json.loads((HERE / "e02_locus.json").read_text())
    rays = d["rays"]
    cert = {(float(r["t"]), r["base"]): r["certified_radius"] for r in json.loads((HERE / "e02_certify.json").read_text())["rows"]}
    out = []
    for t in sorted({r["t"] for r in rays}):
        for base in ["theta", "path3", "path2", "path1", "alpha"]:
            rs = [r for r in rays if r["t"] == t and r["base"] == base]
            hit = [r for r in rs if r["r12_slice"] is not None]
            best = min(hit, key=lambda r: r["r12_slice"])
            checked = [r for r in rs if "r20_slice" in r]
            any_hit = [r for r in checked if any(r.get(k) is not None for k in ("r12_slice", "r20_slice", "r24_slice"))]
            first12 = [r for r in any_hit if r["r12_slice"] is not None and all(
                r.get(k) is None or r[k] >= r["r12_slice"] for k in ("r20_slice", "r24_slice"))]
            out.append(dict(t=t, base=base, rays=len(rs), rays_reaching_sigma_within_6=len(hit),
                            distance_upper_bound=best["r12_slice"], nearest_direction=best["direction"],
                            median=sorted(r["r12_slice"] for r in hit)[len(hit) // 2],
                            feynman_first_by_at_most=max(r["r12_slice"] - r["r12_feynman"] for r in hit),
                            higher_sectors_checked=len(checked), checked_rays_with_any_instability=len(any_hit),
                            sector12_first_among_those=len(first12),
                            certified_ball_radius=cert.get((t, base))))
            print(out[-1], flush=True)
    (HERE / "e02_summary.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
