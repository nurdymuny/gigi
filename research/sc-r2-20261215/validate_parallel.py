"""Amendment 3 validation: the parallel radial spectrum reproduces the cached serial one (stiff block, g2 = 0.002, the
28 Nov constants), string for string; and down() rounds down."""
import sys, json, time, math
sys.path.insert(0, "scripts")
from flint import arb
import helike_sc_r2_lehmann as R
if __name__ == "__main__":
    cached = json.load(open("research/sc-r2-20261126/cache/r2_radial_spectrum_a15521cbf95d6e26.json"))
    # the 28 Nov stiff inputs: w2t as float(lower) then, beta_v "0.003756", c 0; ecut from the cache key search below
    import hashlib, helike_sc_r1 as r1
    M = r1.Model(0.002)
    w2t_old = float(arb((min(M.w2[3:], key=lambda x: float(x.mid())) - arb("0.17")).lower()))
    found = None
    import itertools
    # recover ecut: max floating stiff level used + 0.5 (search the key over the floating stiff levels)
    import dryrun_helike_sc_lehmann_homotopy as dr
    fl, _, _ = dr.radial_levels(w2t_old, dr.LV, 0.003756, 0.0, 30.0)
    for l, E, _ in fl:
        ecut = E + 0.5
        key = hashlib.sha256(repr((w2t_old, dr.LV, "0.003756", 0, ecut, R.ctx.prec)).encode()).hexdigest()[:16]
        if key == "a15521cbf95d6e26":
            found = ecut
    print(f"stiff ecut recovered from the cache key: {found}")
    t0 = time.time()
    spec, lstop = R.spectrum_parallel(w2t_old, dr.LV, "0.003756", 0, found, 8)
    mine = [(l, E.str(radius=True, more=True)) for l, E in spec]
    same = [tuple(x) for x in cached] == mine
    print(f"parallel: {len(spec)} levels (l < {lstop}) in {time.time() - t0:.0f} s; identical to the cached serial spectrum: {same}")
    from helike_sc_r1_spectrum import RadialBlock
    t0 = time.time()
    sspec, _ = RadialBlock(arb(w2t_old), arb(dr.LV), arb("0.003756"), arb(0)).spectrum(found)
    serial = [(l, E.str(radius=True, more=True)) for l, E in sspec]
    print(f"serial, this environment: {len(sspec)} levels in {time.time() - t0:.0f} s; parallel identical to it, string for string: {serial == mine}")
    rad_par = max(abs(float(arb(a[1]).rad()) - float(arb(b[1]).rad())) for a, b in zip(serial, mine))
    mid_par = max(abs(float((arb(a[1]).mid() - arb(b[1]).mid()))) for a, b in zip(serial, mine))
    ov_par = all(a[0] == b[0] and arb(a[1]).overlaps(arb(b[1])) for a, b in zip(serial, mine))
    print(f"parallel vs serial, this environment: same count {len(serial) == len(mine)}, same l and overlapping {ov_par}, "
          f"largest midpoint difference {mid_par:.1e}, largest radius difference {rad_par:.1e}")
    worst_mid = max(abs(float((arb(a[1]) - arb(b[1])).mid())) for a, b in zip(cached, mine))
    overlap = all(arb(a[1]).overlaps(arb(b[1])) and a[0] == b[0] for a, b in zip(cached, mine))
    print(f"against the 28 Nov cache: same count {len(cached) == len(mine)}, same l and overlapping enclosures {overlap}, "
          f"largest midpoint difference {worst_mid:.1e}")
    if not same:
        for a, b in zip(cached, mine):
            if tuple(a) != b:
                print("  first difference:", a, b); break
    x = arb(1) / 3
    print(f"down(1/3) = {R.down(x)!r} <= 1/3: {bool(arb(R.down(x)) <= x)}; down(-1/3) = {R.down(-x)!r} <= -1/3: {bool(arb(R.down(-x)) <= -x)}")
