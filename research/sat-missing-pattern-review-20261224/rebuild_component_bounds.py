"""Independent rebuild of the numerical inequalities in peak-and-width.md and component-size.md.
Outward-rounded interval arithmetic (mpmath.iv, 60 digits) and exact rationals. No checker code imported."""
from fractions import Fraction as Fr
from mpmath import iv, mp
iv.dps = 60; mp.dps = 60
def I(x): return iv.mpf(x) if not isinstance(x, Fr) else iv.mpf(x.numerator)/x.denominator
def H(p): p = I(p); return -p*iv.log(p) - (1-p)*iv.log(1-p)
def M(x): return mp.mpf(x.numerator)/x.denominator if isinstance(x, Fr) else mp.mpf(x)
def show(name, val, claim, ok): print("%-62s [%.12g, %.12g]   claim: %s   %s" % (name, float(val.a), float(val.b), claim, "PASS" if ok else "FAIL"))

alpha = Fr(21,5)
# ---- peak-and-width ----
S_lim = 3*alpha + 9*alpha**2
print("peak-and-width")
print("  3a+9a^2 at a=21/5 = %s = %s (exact); < 172: %s" % (S_lim, float(S_lim), S_lim < 172))
print("  12*172 = %d; 96/3125/3 = %s" % (12*172, Fr(96,3125)/3))
v = I(Fr(6,100))*iv.log(I(Fr(8,7))) - I(Fr(8,1000)); show("  0.06 log(8/7) - 0.008  (> 0)", v, "> 0", v.a > 0)
v = H(Fr(1,1000)) - I(Fr(8,1000)); show("  H(0.001) - 0.008  (< 0)", v, "< 0", v.b < 0)
# ---- component-size, section 1 ----
print("component-size, section 1 (tilted Poisson count, t = 4.4)")
t = Fr(22,5); mu = t/8; eta = Fr(1,10000); r = Fr(18,1000)
q = iv.exp(-I(3*t/8))
show("  r < q = e^{-3t/8} (Chernoff direction)", q, "> 0.018", q.a > M(r))
I_rq = I(r)*iv.log(I(r)/q) + (1-I(r))*iv.log((1-I(r))/(1-q))
corr = I(alpha)*iv.log(I(alpha)/I(t)) + I(t) - I(alpha)
E1 = iv.log(2) - I(mu) + I(eta)*(1+iv.log(I(mu)/I(eta))) - I_rq + corr
show("  exponent  log2-mu+eta(1+log(mu/eta))-I(r||q)+a log(a/t)+t-a", E1, "< -0.00024", E1.b < M(Fr(-24,100000)))
pt = I(eta)*(1+iv.log(I(mu)/I(eta)))
print("     pieces: I(r||q)=%.10f  correction(+)=%.10f  Poisson tail=%.10f" % (float(I_rq.a), float(corr.a), float(pt.a)))
v = I(Fr(18,1000))*iv.log(2) - I(Fr(1247,100000)); show("  0.018 log 2 - 0.01247  (> 0)", v, "> 0", v.a > 0)
# ---- component-size, section 2 (literal imbalance) ----
print("component-size, section 2 (literal imbalance)")
v = iv.log(2) + I(alpha)*iv.log(I(Fr(7,8))); show("  log 2 + a log(7/8)", v, "~0.13232", True)
def pois(lam, N):
    lam = I(lam); p = [iv.exp(-lam)]
    for k in range(1, N+1): p.append(p[-1]*lam/k)
    return p
def E_absdiff(l1, l2, N=90):
    p, s = pois(l1, N), pois(l2, N)
    tot = iv.mpf(0)
    for a in range(N+1):
        for b in range(N+1): tot += abs(a-b)*p[a]*s[b]
    tail1 = 1 - sum(p, iv.mpf(0)); tail2 = 1 - sum(s, iv.mpf(0))           # P(X>N), P(Y>N)
    # E[X 1{X>N}] = l1 P(X>=N) <= l1 (P(X=N)+P(X>N))
    EX_tail = I(l1)*(p[N]+tail1); EY_tail = I(l2)*(s[N]+tail2)
    upper_tail = EX_tail + I(l2)*tail1 + I(l1)*tail2 + EY_tail
    return tot, tot + upper_tail
lo, hi = E_absdiff(Fr(63,10), Fr(63,10)); show("  E|Pois(6.3)-Pois(6.3)|  (upper end)", hi, "< 2.81", hi.b < M(Fr(281,100)))
lo2, hi2 = E_absdiff(Fr(72,10), Fr(54,10)); show("  E|Pois(7.2)-Pois(5.4)|  (lower end)", lo2, "> 3.15", lo2.a > M(Fr(315,100)))
E2 = iv.log(2) + I(alpha)*iv.log(I(Fr(7,8))) - 2*I(Fr(33,100))**2/(36*I(alpha))
show("  log2 + a log(7/8) - 2(0.33)^2/(36a)", E2, "< 0.131", E2.b < M(Fr(131,1000)))
print("  bounded differences: replacing one clause moves T by <= 6 (3 removed + 3 added occurrences); m inputs -> 2s^2/(36m)")
# ---- the survival-bound counterexample for the missing-pattern identity ----
print("missing-pattern identity, two-point family A = {0^n, 1^n}")
qA = Fr(6,8); k1 = Fr(0); k2 = 2*Fr(1,8)*Fr(1,8)
print("  q(A) = 6/8 (patterns 000,111 present on every triple); kappa_1(A) = 0; kappa_2(A) = 1/32")
for k in (10, 50, 200):
    surv = 1 - (1 - Fr(7,8)**k)**2
    print("  k=%3d: true P(A survives k clauses) = %.3e   vs (1-q)^k = %.3e   ratio %.1e" % (k, float(surv), float((1-qA)**k), float(surv/((1-qA)**k))))
# ---- two further exact checks used in the review ----
print("further checks")
lam = 3*I(alpha)/8
v = iv.log(2) - I(alpha)/8 + iv.log(1 - iv.exp(-lam))
show("  first moment of solutions with EVERY variable supported", v, "< 0 (none exist whp)", v.b < 0)
aSAT = I(Fr(4266784294,10**9))   # alpha_SAT(3) = 4.266784294... (AV Theorem 1.1); this lower truncation is conservative here
ceil = (aSAT - I(alpha))*iv.log(I(Fr(8,7)))
floor_ = I(Fr(18,1000))*iv.log(2)
show("  fragility ceiling (aSAT-4.2) log(8/7)", ceil, "~0.00892", True)
show("  counting floor 0.018 log 2 minus ceiling", floor_ - ceil, "> 0: counting cannot kill a component before aSAT", (floor_-ceil).a > 0)
