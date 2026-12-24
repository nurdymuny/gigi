"""Aggregate the instance logs in runs/ (exploratory, unregistered)."""
import glob, re, os
def rd(f): return open(f).read()
def num(pat, s, cast=float):
    m = re.search(pat, s); return cast(m.group(1)) if m else None
print("== census: solutions y from perturbed restarts around sigma; |W| = forced disagreement / n;")
print("   sources = vertices of W with no in-edge from W in the forcing digraph of sigma")
for fam in ("random", "planted"):
    bins = {}
    for f in sorted(glob.glob(f"runs/census_{fam}_*.txt")):
        for line in open(f):
            if not line.startswith("W "): continue
            w = float(re.search(r"\|W\|=([\d.]+)", line).group(1)); src = float(re.search(r"sources/W=([\d.]+)", line).group(1))
            k = int(w * 100); bins.setdefault(k, []).append(src)
    print(f"  {fam}: bin of |W|/n (width 0.01): count, mean sources/|W|")
    for k in sorted(bins):
        print(f"    [{k/100:.2f},{(k+1)/100:.2f}) {len(bins[k]):3d}  sources/W={sum(bins[k])/len(bins[k]):.3f}")
print()
print("== closure classes inside D = Delta(sigma,tau): seeds = random forced variables and forcing cycles, 400 per pair")
tot_small = tot = 0; rows = []
for f in sorted(glob.glob("runs/dclosure_*.txt")):
    s = rd(f); b = os.path.basename(f)[:-4]
    if "RESULT" not in s: print(f"  {b}: unsolved"); continue
    d = num(r"d\(sig,tau\)/n=([\d.]+)", s); h = [int(v) for v in re.search(r"1\):((?: \d+)+)", s).group(1).split()]
    fd = num(r"forced=([\d.]+)", s); hc = num(r"HornCore\(D\)=([\d.]+)", s); mx = num(r"max=(\d+)", s, int)
    mid = sum(h[1:6]); big = [k for k in range(6, 11) if h[k] > 0]
    band = f"[{big[0]/10:.1f},{(big[-1]+1)/10:.1f})" if big else "-"
    print(f"  {b}: d={d:.4f} forced(D)={fd:.4f} HornCore(D)/|D|={hc/d:.3f} small(<0.1)={h[0]} middle[0.1,0.6)={mid} "
          f"giant band={band} max closure={mx}")
    if "random" in b and d > 0.15: tot_small += h[0]; tot += sum(h); rows.append((b, mid))
print(f"  distant random pairs: {len(rows)} pairs, {tot} seeds, small closures {tot_small} ({tot_small/tot:.3f}), "
      f"closures in [0.1,0.6): {sum(m for _, m in rows)}")
print("\n== rotation growth from sigma: unions of accepted rotations (fully supported, exact solution after each)")
for f in sorted(glob.glob("runs/rotate_*.txt")):
    s = rd(f); b = os.path.basename(f)[:-4]
    r = re.search(r"RESULT rotate n=(\d+) \|F\|=([\d.]+) Horn=([\d.]+) .*accepted=(\d+) rejected=(\d+) maxpeak=(\d+)", s)
    dep = num(r"max depth=(\d+)", s, int); unf = num(r"unforced=([\d.]+)", s)
    print(f"  {b}: unforced={unf:.4f} whitening depth={dep} |F|={float(r.group(2)):.4f} Horn core={float(r.group(3)):.4f} "
          f"accepted={r.group(4)} attempts rejected={r.group(5)} max peak={r.group(6)}")
print("\n== rotation walk sigma -> tau (flat-face moves + repair closures inside D, re-based each step)")
for f in sorted(glob.glob("runs/rotwalk_*.txt")):
    s = rd(f); b = os.path.basename(f)[:-4]
    r = re.search(r"RESULT rotwalk n=(\d+) d0=([\d.]+) reached=(\d) steps=(\d+) free_moves=(\d+) maxpeak=(\d+) \(([\d.]+)n\)", s)
    if not r: print(f"  {b}: unsolved"); continue
    fs = re.search(r"steps=1 free=(\d+) last\(size=(\d+) peak=(\d+)\)", s)
    print(f"  {b}: d0={r.group(2)} reached={r.group(3)} closure steps={r.group(4)} free moves={r.group(5)} "
          f"max peak={r.group(6)} ({r.group(7)}n); first closure size={fs.group(2) if fs else '-'}")

print("\n== rejected rotation closures (guided, random n=2000 seed 1, first 40 rejections; DIAG run)")
s = rd("runs/rotate_diag_random_2000_1.txt")
rej = re.findall(r"reject: cycle=(\d+) closure=(\d+) reason=(\w+)", s)
sizes = [int(c) for _, c, _ in rej]; reasons = {}
for _, _, rs in rej: reasons[rs] = reasons.get(rs, 0) + 1
print(f"  {len(rej)} rejections: closure size at rejection min={min(sizes)} max={max(sizes)} mean={sum(sizes)/len(sizes):.0f} "
      f"of n=2000; reasons {reasons}; cycle lengths {min(int(c) for c,_,_ in rej)}-{max(int(c) for c,_,_ in rej)}")
