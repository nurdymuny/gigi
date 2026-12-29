"""Exact Taylor certificate for The Lowest Note: partial sums in s=(t-1)/(t+1).

Requires python-flint. No tower files, fits, floating point calculations or
sampled spin blocks. The right-spin variable h=1/N is formal throughout.
"""
from math import comb
from flint import fmpq as Q, fmpq_mpoly_ctx, fmpq_poly as Poly

ORDER = 36
CTX = fmpq_mpoly_ctx.get(("h", "u"))
h, u = CTX.gens()
one, zero = CTX.constant(1), CTX.constant(0)
delta = 1 - h*h
SIGNS = (1, -1)
SPIN = (1, 0, -1)


def require(ok, what):
    if not ok:
        raise ArithmeticError(what)


def trim(p):
    """Projection to Q[h,u]/(h^3) for the finite pole correction."""
    return CTX.from_dict({m: c for m, c in p.to_dict().items() if m[0] < 3})


class S:
    """Polynomial-coefficient series in v, with s=delta*v, through ORDER."""
    def __init__(self, data):
        self.a = list(data)
        self.a.extend([zero]*(ORDER+1-len(self.a)))

    def __add__(self, other):
        if isinstance(other, S):
            return S(x+y for x, y in zip(self.a, other.a))
        return S([self.a[0]+other]+self.a[1:])

    __radd__ = __add__

    def __neg__(self):
        return S(-x for x in self.a)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return -self + other

    def __mul__(self, other):
        if not isinstance(other, S):
            return S(x*other for x in self.a)
        a, b = self.a, other.a
        return S(sum((a[j]*b[k-j] for j in range(k+1)), zero)
                 for k in range(ORDER+1))

    __rmul__ = __mul__

    def reciprocal(self):
        require(self.a[0] == one, "inverse needs unit constant")
        b = [one]
        for k in range(1, ORDER+1):
            b.append(-sum((self.a[j]*b[k-j] for j in range(1, k+1)), zero))
        return S(b)

    def root(self):
        require(self.a[0] == one, "root needs unit constant")
        b = [one]
        for k in range(1, ORDER+1):
            b.append((self.a[k]-sum((b[j]*b[k-j] for j in range(1, k)), zero))/2)
        return S(b)

    def shift(self, offset):
        if offset == 0:
            return self
        return S(c.compose(h, u+2*offset*h) for c in self.a)

    def low(self):
        return S(trim(x) for x in self.a)

    def log_low(self):
        # W(0)=1+/-h; compute log W through h^2 from W'=W(log W)'.
        d = self.a[0]-1
        require(d == h or d == -h, "frequency at round point")
        inv0 = 1-d+d*d
        b = [d-d*d/2]
        for k in range(1, ORDER+1):
            r = self.a[k]*k-sum((b[j]*self.a[k-j]*j for j in range(1, k)), zero)
            b.append(trim(r*inv0)/k)
        return S(b)


def over_delta(p):
    out = p/delta
    require(out*delta == p, "inexact division by 1-h^2")
    return out


def scaled_inverse(freq, sign):
    """Return delta/freq where freq(0)=1+sign*h (or 1)."""
    if sign == 0:
        return freq.reciprocal()*delta
    a = 1-sign*h
    reduced = S(over_delta(c*a) for c in freq.a)
    return reduced.reciprocal()*a


def bands():
    v = S([zero, one])
    s = v*delta
    t = (1+s)*(1-s).reciprocal()
    inv_t = (1-s)*(1+s).reciprocal()
    root_t = t.root()
    inv_root = root_t.reciprocal()
    r = (1+(t-1)*(h*h)-(1-inv_t)*(u*u)).root()
    wr = {p: r+root_t*(p*h) for p in SIGNS}
    ir = {p: scaled_inverse(wr[p], p) for p in SIGNS}
    # delta / scalar eigenvalue
    scalar_inv = (1-v*(1+s).reciprocal()*(2*u*u)).reciprocal()
    # Diagonal similarity makes the upper links -1, their reverses
    # minus the squared original link. Products close under the trace.
    L = {(a, a): inv_root*(-a*u) if a else root_t*(-2*h) for a in SPIN}
    for a in (1, 0):
        L[a, a-1] = S([-one])
        L[a-1, a] = S([-(1-(u+(1-2*a)*h)**2)/2])
    L[1, -1] = L[-1, 1] = S([])
    L2 = {(a, b): sum((L[a, c]*L[c, b] for c in SPIN), S([]))
          for a in SPIN for b in SPIN}
    proj = {}
    for p in SIGNS:
        denominator = ir[p]*r.reciprocal()*Q(1, 2)
        # delta times the signed-band projector
        proj[p] = {(a, b): (L2[a, b]-wr[-p]*L[a, b]*p)*denominator
                   for a in SPIN for b in SPIN}
    return (wr, ir, proj, scalar_inv, (root_t*2, inv_root*2),
            (inv_t*Q(1, 4), t*Q(1, 4)))


def trace_series():
    """Return delta^5 times the trace and (mod h^3) its half z-derivative."""
    W, I, P, scalar_inv, speed, inv_k = bands()
    logw = {p: W[p].low().log_low() for p in SIGNS}
    dyn = {a: S([]) for a in SPIN}
    correction = {a: S([]) for a in SPIN}

    def add(a, trace, factor):
        dyn[a] = dyn[a] + trace
        correction[a] = correction[a] + (trace.low()*factor).low()

    for p in SIGNS:
        # Combine both single-insertion terms including the moving frame.
        for a in SPIN:
            axial = inv_k[0]*(2*a*a)
            transverse = inv_k[1]*(2-a*a)
            i = 0 if a == 0 else 1
            # Q sees a scalar of weight u-2ah. Its coefficient in the
            # axial-minus-transverse difference is 1 or -1/2.
            moving = ((W[p]*W[p]*inv_k[i]*2-4*h*h)
                      * scalar_inv.shift(-a)*(1 if not a else Q(-1, 2)))
            trace = ((axial-transverse)*delta+moving)*I[p]*P[p][a, a]*(delta**2)
            add(a, trace, -1-logw[p])

        for q in SIGNS:
            for step in (0, -1, 1):
                i = int(step != 0)
                V = W[q].shift(step)
                J = I[q].shift(step)
                half_sum = (W[p]+V)*Q(1, 2)
                invsum = scaled_inverse(half_sum, (p+q)//2)*Q(1, 2)
                vertex = W[p]*p+V*q+speed[i]*h
                kernel = (I[p]*J*invsum*vertex*vertex*inv_k[i]
                          * (-1 if i == 0 else Q(1, 2)))
                # Half the z derivative relative to the signed kernel:
                # -log(V) + log(1+xi)/xi - 1, xi=W/V-1=O(h).
                xi = ((W[p]-V).low()*J.low()*(1+h*h)).low()
                factor = (-logw[q].shift(step)-xi*Q(1, 2)+(xi*xi)*Q(1, 3)).low()
                allowed = [a for a in SPIN if a+step in SPIN]
                for a in allowed:
                    product = S([])
                    for b in allowed:
                        weight = 1 if step else a*b
                        if weight:
                            product += (P[p][a, b]*P[q][b+step, a+step].shift(step))*weight
                    add(a, kernel*product, factor)
    # Return to scalar slots. The starting helicity a puts total weight
    # at u+2ah. Every spurious excursion through an absent link has a
    # zero factor on its way back.
    total = sum((dyn[a].shift(a) for a in SPIN), S([]))
    pole = sum((correction[a].shift(a).low() for a in SPIN), S([]))
    # B_N already takes the second field derivative (2 [x^2]).
    # The kernels above used 1/W and -1/(WV(W+V)); both get the
    # same factor 1/2 from d sqrt(mu)/d mu = 1/(2W).
    return total*Q(1, 2), pole*Q(1, 2)



def average(p):
    """Midpoint-grid moments via exact integration on each cell."""
    terms = p.to_dict()
    H = Poly([0, 1])
    mu = {0: Poly([1])}
    for k in range(2, max((b for a, b in terms), default=0)+1, 2):
        mu[k] = Poly([Q(1, k+1)])
        for j in range(2, k+1, 2):
            mu[k] -= mu[k-j].left_shift(j)*Q(comb(k, j), j+1)
    result = Poly([])
    for (a, b), coeff in terms.items():
        if b % 2 == 0:
            result += mu[b].left_shift(a)*coeff
    require(result(-1*H) == result, "odd averaged coefficient")
    return result


def choose(a, b):
    if a < 0:
        return (-1)**b*comb(b-a-1, b)
    return comb(a, b)


def sum_rational(P, d):
    """Sum N*(P(1/N)/(1-N^-2)^d - P(0)) over N>=2.

    Output is a dict: key 0 denotes 1, key j denotes zeta(j).
    """
    require(P[2]+d*P[0] == 0, "uncancelled simple pole")
    e = {k: c for k, c in enumerate(P.coeffs()) if c}
    # Principal parts at 0 and 1. Oddness fixes the ones at -1.
    at0 = {}
    for k, c in e.items():
        for j in range(max(0, (k-2*d)//2)):
            r = k-2*d-1-2*j
            at0[r] = at0.get(r, 0) + c*(-1)**d*comb(d+j-1, j)
    shifted = [sum((c*choose(2*d+1-k, j) for k, c in e.items()), Q(0))
               for j in range(d)]
    at1 = {d-j: sum((shifted[j-i]*Q(choose(-d, i), 2**(d+i))
                     for i in range(j+1)), Q(0)) for j in range(d)}
    # Clear denominators to check the partial-fraction identity.
    X = Poly([0, 1])
    power = max(at0, default=0)
    common = (X**power)*(X**2-1)**d
    lhs = sum((c*X**(power+2*d+1-k) for k, c in e.items()), Poly([]))-P[0]*X*common
    rhs = sum((c*(common/X**k) for k, c in at0.items()), Poly([]))
    for k, c in at1.items():
        rhs += c*(common/(X-1)**k-(-1)**k*(common/(X+1)**k))
    require(lhs == rhs, "partial fraction identity")
    answer = {0: -sum(at0.values(), Q(0))}
    for k in sorted(set(at0) | set(at1)):
        c = at1.get(k, Q(0))
        answer[0] += c*(-1)**k*(1+Q(1, 2**k))
        z = at0.get(k, Q(0)) + (1-(-1)**k)*c
        require(not z or (k >= 3 and k % 2), "non-odd zeta term")
        if z:
            answer[k] = z
    return answer


def coefficients():
    total, pole = trace_series()
    result = []
    for n in range(ORDER+1):
        d = n+5
        P, J = average(total.a[n]), average(pole.a[n])
        row = sum_rational(P, d)
        row[0] -= Q(13, 12)*P[0]
        row[0] += J[2]+d*J[0]
        result.append({k: v for k, v in row.items() if v})
    require(not result[0], "round symmetry")
    require(result[1] == {0: Q(41, 48), 3: Q(-16, 5), 5: Q(2)}, "B.10")
    return result


def zeta_bounds(m, size=320):
    # Euler transform of the alternating series. Each inner forward
    # difference is in [0,1] by the integral for 1/(j+1)^m.
    value = Q(0)
    for j in range(size):
        weight = sum(comb(k, j)*2**(size-1-k) for k in range(j, size))
        value += Q((-1)**j*weight, 2**size*(j+1)**m)
    scale = 1-Q(1, 2**(m-1))
    return value/scale, (value+Q(1, 2**size))/scale


def decimal_box(lo, hi, places=8):
    scale = 10**places
    def floor(x):
        return int(x.numerator)//int(x.denominator)
    def display(x):
        return ("-" if x < 0 else "")+str(abs(x)//scale)+"."+str(abs(x)%scale).zfill(places)
    return "["+display(floor(lo*scale))+", "+display(-floor(-hi*scale))+"]"


def certificate():
    rows = coefficients()
    constants = {m: zeta_bounds(m) for m in sorted(set().union(*rows)-{0})}
    constants[0] = (Q(1), Q(1))

    def enclosure(row):
        lo, hi = Q(0), Q(0)
        for m, a in row.items():
            u, v = constants[m]
            lo += a*(u if a >= 0 else v)
            hi += a*(v if a >= 0 else u)
        return lo, hi

    lower = upper = Q(0)
    for n, row in enumerate(rows[1:], start=1):
        lo, hi = enclosure(row)
        lower += lo
        upper += hi
        print("n =", n, "c", decimal_box(lo, hi), "C", decimal_box(lower, upper))
        if n <= 3:
            print("  exact:", " ".join(str(k)+":"+str(row[k]) for k in sorted(row)))
        require(hi < 0 and upper < 0, "strict coefficient or partial sum sign")
    # Substitute s=y/(2+y), then use the Bernstein conversion on [0,1/50].
    power = []
    for j in range(1, 16):
        power.append({m: sum((Q((-1)**(j-n)*comb(j-1, n-1), 2**j)*rows[n].get(m, 0)
                              for n in range(1, j+1)), Q(0)) for m in constants})
    for k in range(15):
        row = {m: sum((power[j][m]*Q(comb(k, j), comb(14, j)*50**j)
                       for j in range(k+1)), Q(0)) for m in constants}
        lo, hi = enclosure(row)
        print("d", k, decimal_box(lo, hi))
        require(hi < -Q(459, 1000), "Bernstein bound")


if __name__ == "__main__":
    certificate()

