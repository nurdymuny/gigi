"""The Berger tower sums of lowest_note_berger_tower.py, split over processes for large stretch.

Usage:  python3 -I lowest_note_berger_tower_chunked.py T OUT.json NCHUNKS
Same block function (block_values), same seven proper-time cutoffs, same block grid l = 1/2, 1, ... up to
l_max = (6/sqrt(sigma_min)) max(1, sqrt(t/3)), same normalization by k1 = 4t, k2 = 4/t and the same output format as
`lowest_note_berger_tower.py sums`. Only the order of summation changes: the grid is cut into NCHUNKS consecutive
ranges of roughly equal cost (cost of a block grows like l) and the partial sums are added in order."""
import os, sys, json, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import lowest_note_berger_tower as tw

def chunk(args):
    t, ls, last = args
    R = {s: [0.0, 0.0] for s in tw.SIGMAS}; near = 0.0
    for l in ls:
        bv = tw.block_values(l, t, tw.SIGMAS)
        for s in tw.SIGMAS: R[s][0] += bv[s][0]; R[s][1] += bv[s][1]
        if l > last - 3: near = max(near, max(abs(bv[s][0]) + abs(bv[s][1]) for s in tw.SIGMAS))
    return R, near

if __name__ == "__main__":
    t, out, n = float(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    lmax = (6 / np.sqrt(min(tw.SIGMAS))) * max(1.0, np.sqrt(t / 3))
    grid = [0.5 * k for k in range(1, int(2 * lmax) + 1) if 0.5 * k <= lmax]
    cuts = [0] + [int(np.searchsorted(grid, lmax * np.sqrt(k / n))) for k in range(1, n)] + [len(grid)]
    parts = [grid[a:b] for a, b in zip(cuts, cuts[1:]) if b > a]
    t0 = time.time()
    with Pool(len(parts)) as pool:
        res = pool.map(chunk, [(t, p, grid[-1]) for p in parts])
    k1, k2 = 4 * t, 4 / t; pred = 11 * np.sqrt(t) / 12
    R = {s: [sum(r[0][s][0] for r in res), sum(r[0][s][1] for r in res)] for s in tw.SIGMAS}
    near = max(r[1] for r in res)
    out_sums = {s: (R[s][0] / k1, R[s][1] / k2) for s in tw.SIGMAS}
    print(f"t = {t}: blocks up to l = {grid[-1]:.1f} in {time.time() - t0:.0f}s ({len(parts)} chunks); largest block term near the cut {near:.1e}")
    for s in tw.SIGMAS:
        a, b = out_sums[s]
        print(f"  sigma={s:.4e}: H1/k1 = {a:+.8f}  H2/k2 = {b:+.8f}  diff = {a - b:+.8f}  | minus (11 sqrt(t)/12) log sigma: {a - pred*np.log(s):+.6f}, {b - pred*np.log(s):+.6f}")
    json.dump({"t": t, "sums": {str(s): out_sums[s] for s in tw.SIGMAS}}, open(out, "w"), indent=1)
