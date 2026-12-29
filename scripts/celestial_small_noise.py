"""How small shared noise changes the best reading on a sixfold record (Two Windows, Section 11).

Exploratory, not registered. Normalization M = U0 = 1, record [1, 6], p = 1 unless stated. Objective of
Theorem 11.2: Phi(W) = b(W) + eta N(W) over even W with W = 1 on (-1, 1), W = 0 off [-6, 6] and int W = 0, where
    b(W) = int_1^inf R_W(s) p s^(-p-1) ds,  R_W(s) = ess sup_{0<u<s} |1 - W(u)|   (cell form (11.5) for steps),
    pi^2 N(W)^2 = sum_{i>j} d_i d_j m_ij^2 log m_ij     over the jumps d_i of W at x_i, m_ij = |x_i - x_j| (11.6).
W* = 1 on (0, 3), -1 on (3, 6) is the noiseless optimum (Theorem 11.1): b = 2/3, N* = sqrt(108 log(27/16))/pi.

Stages (python3 -I scripts/celestial_small_noise.py STAGE):
  controls      b, N and compensation for W* and for the endpoint rule W0 (N(W0) = 0.9086596966 in the paper)
  restricted    regret of the local smoothings of the jump at 3 (split into two half jumps, linear ramp)
  family        the sliding pair W_a = (6 I_a - a I_6)/(6 - a): N'(3), optimal a(eta), regret, against eta^2 law
  edge          where the sliding pair reaches the core edge a = 1, against the x -> 1 candidate of Theorem 11.4
  unrestricted  all step weights on a graded grid (SLSQP, epigraph form of the running maximum); writes CSVs
"""
import sys, math
from pathlib import Path
import numpy as np
import mpmath as mp
from scipy.optimize import minimize

mp.mp.dps = 40
NST = math.sqrt(108 * math.log(27 / 16)) / math.pi
OUT = Path(__file__).resolve().parent.parent / "research" / "celestial-small-noise-20261228"

# ---------------------------------------------------------------- bias and noise of a step weight
def bias(nodes, W, p=1.0):
    """Cell form (11.5): nodes 1 = t0 < ... < tN = 6, W[j] on cell (t_j, t_{j+1})."""
    r, b = 0.0, 0.0
    for j in range(1, len(nodes)):
        r = max(r, abs(1 - W[j - 1]))
        b += r * (nodes[j - 1] ** -p - nodes[j] ** -p)
    return b + max(r, 1.0) * 6.0 ** -p

def jumps(nodes, W):
    d = np.diff(np.concatenate([[1.0], W, [0.0]]))          # jumps at +t_k, k = 0..N
    x = np.asarray(nodes, float); keep = np.abs(d) > 0
    x, d = x[keep], d[keep]
    return np.concatenate([-x[::-1], x]), np.concatenate([-d[::-1], d])

def noise(nodes, W):
    x, d = jumps(nodes, W)
    m = np.abs(x[:, None] - x[None, :]); np.fill_diagonal(m, 1.0)
    return math.sqrt(max(0.5 * float(d @ (m * m * np.log(m)) @ d), 0.0)) / math.pi

def phi_star(eta):
    return mp.mpf(2) / 3 + eta * mp.sqrt(108 * mp.log(mp.mpf(27) / 16)) / mp.pi

# ---------------------------------------------------------------- local smoothings of the jump at 3
def phi_split(h, eta):
    """Half jumps at 3 - h and 3 + h (exact, 40 digits)."""
    h = mp.mpf(h); b = 1 / (3 - h) + 1 / (3 + h)
    x = [-6, -(3 + h), -(3 - h), 3 - h, 3 + h, 6]; d = [-1, 1, 1, -1, -1, 1]
    s = mp.fsum(d[i] * d[j] * (x[i] - x[j]) ** 2 * mp.log(abs(x[i] - x[j])) for i in range(6) for j in range(i))
    return b + eta * mp.sqrt(s) / mp.pi

def ramp(h, M=200):
    """Linear ramp from 1 to -1 over [3 - h, 3 + h] as M equal steps; symmetric, so the area is unchanged."""
    inner = 3 - h + np.arange(M + 1) * (2 * h / M)
    nodes = np.concatenate([[1.0], inner, [6.0]])
    W = np.concatenate([[1.0], 1 - 2 * (np.arange(1, M + 1) - 0.5) / M, [-1.0]])
    return nodes, W

def phi_ramp(h, eta):
    nodes, W = ramp(h)
    return bias(nodes, W) + eta * noise(nodes, W)

def golden(fun, lo, hi, it=120):
    g = (math.sqrt(5) - 1) / 2
    a, b = lo, hi; c, d = b - g * (b - a), a + g * (b - a); fc, fd = fun(c), fun(d)
    for _ in range(it):
        if fc < fd: b, d, fd = d, c, fc; c = b - g * (b - a); fc = fun(c)
        else: a, c, fc = c, d, fd; d = a + g * (b - a); fd = fun(d)
    return (a + b) / 2

def best_local(kind, eta):
    if kind == "split":
        v = golden(lambda v: float(phi_split(math.exp(v), eta)), -40.0, 0.0)
        return math.exp(v), float(phi_star(eta) - phi_split(math.exp(v), eta))
    v = golden(lambda v: phi_ramp(math.exp(v), eta), math.log(1e-6), math.log(1.9))
    return math.exp(v), float(phi_star(eta)) - phi_ramp(math.exp(v), eta)

# ---------------------------------------------------------------- the sliding pair
def N2_pair(a):
    """pi^-2 sum over the four jumps of W_a: +-a of size -+K, +-6 of size +-k (K = 6/(6-a), k = a/(6-a))."""
    a = mp.mpf(a); K = 6 / (6 - a); k = a / (6 - a)
    return (2 * k * K * ((6 + a) ** 2 * mp.log(6 + a) - (6 - a) ** 2 * mp.log(6 - a))
            - 144 * k ** 2 * mp.log(12) - 4 * a ** 2 * K ** 2 * mp.log(2 * a)) / mp.pi ** 2

def N_pair(a): return mp.sqrt(N2_pair(a))
def b_pair(a, p=1): return 6 / (mp.mpf(a) ** p * (6 - mp.mpf(a)))

def pair_optimum(eta, p=1, a0=None):
    eta = mp.mpf(eta)
    f = lambda a: b_pair(a, p) + eta * N_pair(a)
    a = mp.findroot(lambda a: mp.diff(f, a), a0 if a0 is not None else max(mp.mpf('1.05'), 3 - 5 * eta))
    return a, f(a)

# ---------------------------------------------------------------- the Theorem 11.4 quantities (Section 11.4)
def Phi_b(b, s):
    s = mp.mpf(s); return (b + s) * mp.log(b + s) + ((b - s) * mp.log(abs(b - s)) if b != s else 0)

def V(s): return Phi_b(6, s) - 6 * Phi_b(1, s)

def Lt(t): return t * t * mp.log(abs(t)) / 2 if t != 0 else mp.mpf(0)
def Pv(x): return Lt(6 + x) - Lt(6 - x) - 6 * (Lt(1 + x) - Lt(1 - x))

def edge_candidate(p):
    """x -> 1 limit of the quotient defining eta_-(p): kappa (p - 1/5)/(V(1) - Vbar)."""
    Vbar = (Pv(6) - Pv(1)) / 5
    kappa = 5 * mp.pi ** 2 * N_pair(1) / 2                      # N_pair(1) = N(W0)
    return kappa * (mp.mpf(p) - mp.mpf(1) / 5) / (V(1) - Vbar)

# ---------------------------------------------------------------- unrestricted step weights
def graded_nodes(fine_lo=2.4, fine_hi=3.6, dfine=0.005, dcoarse=0.05):
    a = np.arange(1.0, fine_lo, dcoarse); b = np.arange(fine_lo, fine_hi, dfine); c = np.arange(fine_hi, 6.0, dcoarse)
    return np.unique(np.round(np.concatenate([a, b, c, [3.0, 6.0]]), 12))

def solve(eta, nodes, W_init):
    N = len(nodes) - 1; dt = np.diff(nodes); aw = 1 / nodes[:-1] - 1 / nodes[1:]
    x = np.concatenate([-nodes[::-1], nodes])
    m = np.abs(x[:, None] - x[None, :]); np.fill_diagonal(m, 1.0); K = m * m * np.log(m)
    Ap = np.zeros((N + 1, N)); cp = np.zeros(N + 1)
    for k in range(N + 1):
        if k < N: Ap[k, k] += 1.0
        if k > 0: Ap[k, k - 1] -= 1.0
    cp[0] = -1.0
    A = np.vstack([-Ap[::-1], Ap]); c = np.concatenate([-cp[::-1], cp])
    def parts(z): return z[:N], z[N:2 * N], z[2 * N]
    def nval(W):
        d = A @ W + c; Q = 0.5 * d @ K @ d; return math.sqrt(Q) / math.pi, d, Q
    def f(z):
        W, r, s = parts(z); return aw @ r + s / 6 + eta * nval(W)[0]
    def gf(z):
        W, r, s = parts(z); _, d, Q = nval(W)
        return np.concatenate([eta * (A.T @ (K @ d)) * 0.5 / (math.pi * math.sqrt(Q)), aw, [1 / 6]])
    rows, rhs = [], []
    for j in range(N):                                         # r_j >= |1 - W_j| and r_j >= r_{j-1}
        g = np.zeros(2 * N + 1); g[N + j] = 1; g[j] = 1; rows.append(g); rhs.append(1.0)
        g = np.zeros(2 * N + 1); g[N + j] = 1; g[j] = -1; rows.append(g); rhs.append(-1.0)
        g = np.zeros(2 * N + 1); g[N + j] = 1
        if j > 0: g[N + j - 1] = -1
        rows.append(g); rhs.append(0.0)
    g = np.zeros(2 * N + 1); g[2 * N] = 1; g[2 * N - 1] = -1; rows.append(g); rhs.append(0.0)   # s >= r_N
    g = np.zeros(2 * N + 1); g[2 * N] = 1; rows.append(g); rhs.append(1.0)                       # s >= 1
    G = np.array(rows); hv = np.array(rhs); E = np.concatenate([dt, np.zeros(N + 1)])
    cons = [{'type': 'ineq', 'fun': lambda z: G @ z - hv, 'jac': lambda z: G},
            {'type': 'eq', 'fun': lambda z: np.array([1 + E @ z]), 'jac': lambda z: E[None, :]}]
    r0 = np.maximum.accumulate(np.abs(1 - W_init))
    res = minimize(f, np.concatenate([W_init, r0, [max(r0[-1], 1.0)]]), jac=gf, constraints=cons,
                   method='SLSQP', options={'ftol': 1e-15, 'maxiter': 3000})
    return res, parts(res.x)[0]

# ---------------------------------------------------------------- stages
def stage_controls():
    print("controls")
    n, w = np.array([1.0, 3.0, 6.0]), np.array([1.0, -1.0])
    print(f"   W*: b = {bias(n, w):.15f} (2/3), N = {noise(n, w):.12f} (closed form {NST:.12f})")
    n0, w0 = np.array([1.0, 6.0]), np.array([-0.2])
    print(f"   W0: b = {bias(n0, w0):.15f} (6/5), N = {noise(n0, w0):.10f} (paper 0.9086596966)")
    print(f"   sliding pair: N(W_3) = {mp.nstr(N_pair(3), 12)}, N(W_1) = {mp.nstr(N_pair(1), 12)}")
    nr, wr = ramp(0.3)
    print(f"   ramp h = 0.3: int_0^6 W = {1 + float(np.sum(wr * np.diff(nr))):.1e}; b - 2/3 = {bias(nr, wr) - 2/3:.6e} "
          f"against (2 sigma^2/27) h^2 = {2 * (1/3) / 27 * 0.09:.6e} (sigma^2 = 1/3 for the uniform profile)")
    print(f"   split h = 0.3: b = {mp.nstr(phi_split(0.3, 0), 15)} against 6/(9 - h^2) = {6 / (9 - 0.09):.15f}")

def stage_restricted():
    print(f"restricted: local smoothings of the jump at 3. Predicted exponents: regret pi^2 N*/27 = {math.pi**2 * NST / 27:.6f}, "
          f"half-width pi^2 N*/54 = {math.pi**2 * NST / 54:.6f}")
    print("   eta    split h*     split regret    ramp h*      ramp regret")
    rows = []
    for eta in (0.5, 0.4, 0.3, 0.25, 0.2, 0.15, 0.12, 0.1, 0.08, 0.06):
        hs, rs = best_local("split", eta); hr, rr = best_local("ramp", eta)
        rows.append((eta, hs, rs, hr, rr))
        print(f"   {eta:<5}  {hs:.4e}  {rs:.6e}    {hr:.4e}  {rr:.6e}")
    print("   local slopes against 1/eta: d log(regret/eta) [split, ramp] and d log h* [split]")
    for (e0, h0, r0, hr0, rr0), (e1, h1, r1, hr1, rr1) in zip(rows, rows[1:]):
        k = 1 / e1 - 1 / e0
        print(f"   1/eta {1/e0:5.2f} -> {1/e1:5.2f}: {(math.log(r1/e1) - math.log(r0/e0))/k:+.4f}, "
              f"{(math.log(rr1/e1) - math.log(rr0/e0))/k:+.4f}; {(math.log(h1) - math.log(h0))/k:+.4f}")

def stage_family():
    Np = mp.diff(N_pair, 3)
    print(f"family: the sliding pair. N'(3) = {mp.nstr(Np, 12)}; b(3 - delta) = 2/3 + (2/27) delta^2 + O(delta^4)")
    print(f"   predicted: regret = (27/8) N'(3)^2 eta^2 = {mp.nstr(mp.mpf(27) / 8 * Np ** 2, 10)} eta^2; "
          f"inner width a = 3 - (27/4) N'(3) eta = 3 - {mp.nstr(mp.mpf(27) / 4 * Np, 10)} eta")
    print("   eta     a(eta)      ratio 6/a   shell level   regret of W*    regret/eta^2   error of the pair")
    for eta in (0.005, 0.01, 0.02, 0.05, 0.1, 0.12, 0.15, 0.2, 0.3, 0.5):
        a, val = pair_optimum(eta)
        reg = phi_star(eta) - val
        print(f"   {eta:<6}  {mp.nstr(a, 8):<10}  {mp.nstr(6 / a, 6):<10}  {mp.nstr(-a / (6 - a), 7):<12}  "
              f"{mp.nstr(reg, 8):<14}  {mp.nstr(reg / mp.mpf(eta) ** 2, 6):<13}  {mp.nstr(val, 10)}")

def stage_edge():
    print("edge: where the sliding pair reaches the core edge a = 1, i.e. eta = -b'(1)/N'(1) for b = 6/(a^p (6-a))")
    Np1 = mp.diff(N_pair, 1)
    known = {'0.3': '0.15480009..10', '0.5': '0.46513221..22', '0.7': '0.77567843..44'}
    for p in ('0.3', '0.5', '0.7', '1'):
        pp = mp.mpf(p)
        eta_pair = -mp.diff(lambda a: b_pair(a, pp), 1) / Np1
        print(f"   p = {p}: pair reaches a = 1 at eta = {mp.nstr(eta_pair, 12)}; Theorem 11.4 candidate at x = 1: "
              f"{mp.nstr(edge_candidate(pp), 12)}; certified lower edge eta_-(p) = {known.get(p, 'none (p > p*)')}")
    print("   ceiling eta_+ = 1.2045935192 (Theorem 11.4)")

def stage_unrestricted():
    OUT.mkdir(parents=True, exist_ok=True)
    nodes = graded_nodes(); mid = 0.5 * (nodes[:-1] + nodes[1:]); Wst = np.where(mid < 3, 1.0, -1.0)
    print(f"unrestricted: {len(nodes) - 1} cells (fine 0.005 on [2.4, 3.6], coarse 0.05 elsewhere), start at W*")
    for eta in (0.2, 0.15, 0.12, 0.1):
        res, W = solve(eta, nodes, Wst)
        val = bias(nodes, W) + eta * noise(nodes, W)
        a, fam = pair_optimum(eta)
        reg_u = float(phi_star(eta)) - val; reg_f = float(phi_star(eta) - fam)
        jump = mid[np.argmax(W < 0)]
        print(f"   eta = {eta}: regret unrestricted {reg_u:.7f}, sliding pair {reg_f:.7f}, difference {reg_u - reg_f:+.1e}; "
              f"shell level {W[-1]:+.6f} (pair {mp.nstr(-a / (6 - a), 6)}); first negative cell at width {jump:.3f} "
              f"(pair a = {mp.nstr(a, 6)}); compensation {1 + float(np.sum(W * np.diff(nodes))):.1e}; "
              f"SLSQP: {res.message} after {res.nit} iterations")
        np.savetxt(OUT / f"unrestricted_eta{eta}.csv", np.column_stack([mid, W]), delimiter=",",
                   header="cell_midpoint,W", comments="", fmt="%.12g")

if __name__ == "__main__":
    stages = {"controls": stage_controls, "restricted": stage_restricted, "family": stage_family,
              "edge": stage_edge, "unrestricted": stage_unrestricted}
    what = sys.argv[1] if len(sys.argv) > 1 else "controls"
    for name in (stages if what == "all" else [what]):
        stages[name]()
