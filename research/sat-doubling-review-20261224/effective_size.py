"""Sizes at which the asymptotic conditions of Where the Doubling Comes From (Theorems 4.1 and 7.1) first hold.
Exact or high-precision arithmetic; no instances."""
import mpmath as mp
mp.mp.dps = 50

print("Room condition 2^t >= 16 t (t+1) sqrt(K), with K = s + t >= t:")
for t in range(1, 21):
    kmax = int(mp.floor((mp.mpf(2) ** t / (16 * t * (t + 1))) ** 2))
    if kmax >= t:
        print(f"  t={t}: holds for {t} <= K <= {kmax}, i.e. s <= {kmax - t}")
    elif t >= 10:
        print(f"  t={t}: no K >= t (largest K allowed is {kmax})")
first = next(t for t in range(1, 200) if int(mp.floor((mp.mpf(2) ** t / (16 * t * (t + 1))) ** 2)) >= t)
print("  first t with any admissible K:", first)

print("\nDegree bound: P(Delta >= d) <= n (12.6 e / d)^d tends to 0 at d = ln n once ln n > 12.6 e^2:")
print("  12.6 e^2 =", mp.nstr(12.6 * mp.e ** 2, 12), "  so n >", mp.nstr(mp.e ** (12.6 * mp.e ** 2), 6))

def bd_ok(n, Dstar):
    return (n + 1) * mp.e ** (-2 * mp.mpf(10) ** -12 * n / Dstar ** 2) < mp.mpf(1) / 2
def first_n(Dfun):
    lo, hi = mp.mpf(10) ** 6, mp.mpf(10) ** 30
    for _ in range(200):
        mid = mp.sqrt(lo * hi)
        if bd_ok(mid, Dfun(mid)): hi = mid
        else: lo = mid
    return hi
print("\nBounded differences, (n+1) exp(-2 (1e-6 n)^2 / (n D*^2)) < 1/2:")
print("  with D* = 1 + 2 ceil(ln n):", mp.nstr(first_n(lambda n: 1 + 2 * mp.ceil(mp.log(n))), 3))
print("  with D* = 63 (pool variables have clause degree <= 31):", mp.nstr(first_n(lambda n: 63), 3))

print("\nSpare directions t* = floor(5e-7 n) >= 6 needs n >=", int(mp.ceil(6 / mp.mpf('5e-7'))))
def room_at(n):
    t = int(mp.floor(mp.mpf('5e-7') * n)); K = int(mp.floor(mp.mpf('0.00217') * n)) + t
    return t >= 6 and mp.mpf(2) ** t >= 16 * t * (t + 1) * mp.sqrt(K)
lo, hi = 10 ** 6, 10 ** 10
while hi - lo > 1000:
    mid = (lo + hi) // 2
    if room_at(mid): hi = mid
    else: lo = mid
print("  room condition at t = t*, K = floor(0.00217 n) + t* first holds near n =", hi)

print("\nAll-reference normalization 2^n (7/8)^m with m = 4.2n: exponent ln 2 + 4.2 ln(7/8) =",
      mp.nstr(mp.log(2) + mp.mpf('4.2') * mp.log(mp.mpf(7) / 8), 10))
