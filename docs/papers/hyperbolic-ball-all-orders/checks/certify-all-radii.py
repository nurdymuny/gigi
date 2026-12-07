"""Theorem C on every radius, not just sample points: the certificate chain of certify-all-dimensions.py evaluated
with R itself an interval. [R_n, 1000] is covered by abutting intervals (width 1/4 up to R = 20, then growing by 5%; an interval
where the width itself costs the margin is bisected, at most six times);
on each one every inequality of the chain is checked for all R in the interval at once. The Rayleigh test interval
is [f R, R] with f on a grid, so R - r0 = (1 - f) R carries no dependency blow-up. Writes all-radii-cover.csv
(n, R_n, number of intervals, worst half-width on the first interval). R > 1000 is handled analytically in the paper."""
import csv
from pathlib import Path

import mpmath as mp
from mpmath import iv

HERE = Path(__file__).resolve().parent
NTERMS = 80
R_START = {2: "7.5", 3: "4.5", 4: "6", 5: "6.5", 6: "6.75", 7: "7", 8: "7.25", 9: "7.5", 10: "7.5"}


def pad(x):
    x = mp.mpf(x)
    return iv.mpf([x - mp.mpf("1e-45") * (1 + abs(x)), x + mp.mpf("1e-45") * (1 + abs(x))])


def chain(n, lo, hi):
    iv.dps = 50
    alpha = mp.mpf(n - 1) / 2
    R_ = iv.mpf([lo, hi])
    W = R_ + pad(mp.digamma(1) - mp.digamma(alpha))
    z3 = pad(mp.zeta(3))
    artanh = lambda y: iv.log((1 + y) / (1 - y)) / 2  # noqa: E731
    if n == 2:
        r, G = iv.mpf("0.44"), z3 * (artanh(iv.mpf("0.88")) - iv.mpf("0.88"))
        Pf = lambda u: 2 * z3 * (2 * u) ** 2 / (1 - (2 * u) ** 2)  # noqa: E731
    else:
        r, G = iv.mpf("0.88"), z3 * (artanh(iv.mpf("0.88")) - iv.mpf("0.88"))
        Pf = lambda u: z3 * u ** 2 / (1 - u ** 2)  # noqa: E731
    W0 = (iv.pi + G) / r
    assert W.a > W0.b, "W0"
    K = iv.mpf("0.9")
    x = 4 / (iv.exp(R_) - iv.exp(-R_)) ** 2
    A_ = iv.mpf(max(mp.mpf(1), (alpha + mp.mpf("0.9")) / 2))
    B_ = iv.mpf(max(mp.mpf(1), (abs(1 - alpha) + mp.mpf("0.9")) / 2))
    ab = (iv.mpf(alpha) + K) / 2 * ((iv.mpf(abs(1 - alpha)) + K) / 2)
    ratio = A_ * B_ * x / (1 - K)
    assert ratio.b < 1, "ratio"
    s = ab * x / (1 - K) / (1 - ratio)
    assert s.b < 0.5, "s"
    L = s / (1 - s)
    e2 = iv.exp(-2 * R_)
    E1 = e2 / (1 - e2) + L / K
    V = alpha * (alpha - 1)
    best = None
    for i in range(0 if V <= 0 else 1, 100):
        f = iv.mpf(i) / 100
        kr2 = iv.pi ** 2 / (R_ * (1 - f)) ** 2
        if V > 0:
            kr2 = kr2 + 4 * iv.mpf(V) / (iv.exp(f * R_) - iv.exp(-f * R_)) ** 2
        if best is None or kr2.b < best.b:
            best = kr2
    k_ray = iv.sqrt(best)
    assert k_ray.b < r.a and k_ray.b < K.a, "k_ray"
    assert (W - Pf(k_ray) - E1).a > 0, "positivity"
    assert (W * k_ray + k_ray * (Pf(k_ray) + E1)).b < 2 * iv.pi.a, "second branch"
    k_up = (iv.pi + G + k_ray * E1) / W
    for _ in range(4):
        tight = (iv.pi + k_up * Pf(k_up) + k_ray * E1) / W
        if tight.b < k_up.b:
            k_up = tight
    assert k_up.b < r.a and (W - Pf(k_up)).a > 0, "k_up"
    eta = k_up * E1 / (W - Pf(k_up))
    q_up = (iv.pi + G) / W
    T = r ** 2 * (W0 / W) ** (NTERMS + 1) / (1 - W0 / W)
    return mp.mpf((T + eta * (2 * q_up + eta)).b)


def cover(n, lo, hi, depth=0):
    """Certify [lo, hi], bisecting where interval width costs the margin; returns (worst bound, interval count)."""
    try:
        return chain(n, lo, hi), 1
    except AssertionError:
        if depth >= 6:
            raise
        mid = (lo + hi) / 2
        b1, c1 = cover(n, lo, mid, depth + 1)
        b2, c2 = cover(n, mid, hi, depth + 1)
        return max(b1, b2), c1 + c2


def main():
    rows = []
    for n, start in R_START.items():
        lo, count, first = mp.mpf(start), 0, None
        while lo < 1000:
            hi = lo + (mp.mpf(1) / 4 if lo < 20 else lo / 20)
            b, c = cover(n, lo, hi)
            first = b if first is None else first
            lo, count = hi, count + c
        rows.append((n, start, count, mp.nstr(first, 3)))
        print(f"n={n}: every R in [{start}, 1000] certified on {count} intervals; worst half-width {mp.nstr(first, 3)}", flush=True)
    with (HERE / "all-radii-cover.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("n", "R_n", "intervals", "half_width_on_first_interval"))
        w.writerows(rows)
    print("PASS: the certificate chain holds on every interval covering [R_n, 1000] for n = 2..10.")


if __name__ == "__main__":
    mp.mp.dps = 50
    main()
