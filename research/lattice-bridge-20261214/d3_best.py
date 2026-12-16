import sys, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import d3_wellcentred as W
C1, M1, els = W.level1()
lab1, rev, orient = W.oriented_link_orbits(M1)
for label, al in (("V2 (all 1/2)", {}), ("best (rounded)", {0: 0.557, 24: 0.6425, 7700: 0.523})):
    P = W.refine(M1, lab1, orient, al)
    Q = W.quality(P, els)
    M = Q["M"]; M.stars()
    print(f"{label}: manifold {Q['ok']}, {M.n} points, {Q['links']} links, {Q['tets']} tets; min barycentric {Q['min_bary']:.4f} "
          f"(outside {Q['outside']}, below 1e-3 {Q['bad']}); link ratio {Q['link_ratio']:.3f}; star1 [{M.star1.min():.3e}, {M.star1.max():.3e}] "
          f"(nonpositive {int((M.star1 <= 0).sum())}), M1 condition {M.star1.max() / M.star1.min():.0f}; star2 [{M.star2.min():.3e}, {M.star2.max():.3e}] "
          f"(nonpositive {int((M.star2 <= 0).sum())})", flush=True)
