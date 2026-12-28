"""Integer and rational verification of fixed continuum witnesses. No optimization.
Usage: python -I -B certify.py [path/to/celestial-minimax-20261228]
"""
import csv
import hashlib
import io
import sys
from contextlib import redirect_stdout
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt, lcm
from pathlib import Path

ARCHIVE = (Path(sys.argv[1]) if len(sys.argv) == 2 else
           Path(__file__).resolve().parents[3] / 'research/celestial-minimax-20261228')
S = 10**72
RATIOS = {1: '14.9684', 2: '7.73594', 4: '4.55127', 6: '3.57098'}


def check(b):
    if not b:
        raise ArithmeticError('certificate condition failed')


def dec(x, places=9, up=True):
    a = x * 10**places
    m = -(-a // 1) if up else a // 1
    q, r = divmod(abs(m), 10**places)
    return ('-' if m < 0 else '') + f'{q}.{r:0{places}d}'


def root(x, k=2):
    """Rational endpoints via an integer kth root."""
    check(x >= 0 and k >= 2)
    z = x * S**k // 1
    if k == 2:
        a = isqrt(z)
    else:
        a, b = 0, 1 << ((z.bit_length()+k-1)//k)
        while b-a > 1:
            m = (a+b)//2
            if m**k <= z:
                a = m
            else:
                b = m
    check(a**k <= z < (a+1)**k)
    return F(a, S), F(a+1, S)


def atan_bounds(m):
    a = sum(F((-1)**i, (2*i+1)*m**(2*i+1)) for i in range(64))
    return a, a+F(1, 129*m**129)


PI_LO = 16*atan_bounds(5)[0] - 4*atan_bounds(239)[1]
PI_HI = 16*atan_bounds(5)[1] - 4*atan_bounds(239)[0]


def series(a, b, n):
    """Integer lower bound on S log(a/b), error at most 6n+1.
    Caller guarantees S times omitted positive tail <= 1.
    Flooring each update loses < 9/8 units, each division < 1.
    """
    c, d = a-b, a+b
    v, w = c*c, d*d
    t = S*c//d
    acc = 0
    for i in range(n):
        acc += t//(2*i+1)
        t = t*v//w
    return 2*acc


check(3*S < 3**161 and 3*S < 512**31)
TABLE = [series(a, 256, 80) for a in range(256, 513)]


@lru_cache(maxsize=16000)
def ilog(m):
    """Bounds in units 1/S. First two arguments to series have z<=1/3;
    the last has z<1/512, by taking the leading nine bits."""
    e = m.bit_length()-1
    a = (m << 8) >> e
    v = e*TABLE[-1]+TABLE[a-256]+series(m << 8, a << e, 15)
    return v, v+(e+1)*481+91


def log(x):
    a, b = ilog(x.numerator)
    c, d = ilog(x.denominator)
    return F(a-d, S), F(b-c, S)


def load(tag, n, h):
    p = str(h//2) if h % 2 == 0 else f'{h//2}.5'
    src = ARCHIVE / f'{tag}_n{n}_p{p}_m24.csv'
    # Normalize line endings only for the displayed digest.
    raw = src.read_bytes().replace(b'\r\n', b'\n')
    rows = list(csv.reader(raw.decode('ascii').splitlines()))
    check(rows[0] == ['u', 'W' if tag == 'window' else 'c'])
    x, y = map(list, zip(*((F(u), F(v)) for u, v in rows[1:])))
    check(x[0] == y[-1] == 0 and all(a < b for a, b in zip(x, x[1:])))
    check(not n or y[0] == 0)
    print(src.name, len(x), hashlib.sha256(raw).hexdigest())
    return x, y


def norm(x, y, n, dual):
    """Squared norm, reflected to both sides; only i>j is summed."""
    x = [-a for a in x[:0:-1]] + x
    y = [(-1)**n*b for b in y[:0:-1]] + y
    slopes = [F(0)] + [(b-a)/(r-l) for l, r, a, b in
                        zip(x, x[1:], y, y[1:])] + [F(0)]
    jumps = [b-a for a, b in zip(slopes, slopes[1:])]
    for j in range(3 if dual else 2):
        check(sum(d*u**j for d, u in zip(jumps, x)) == 0)
    D = lcm(*(a.denominator for a in x))
    knots = [(int(u*D), d*S//1) for u, d in zip(x, jumps) if d]
    k = 4 if dual else 2
    value = err = 0
    for i, (u, b) in enumerate(knots):
        for v, a in knots[:i]:
            m = u-v
            lo, hi = ilog(m)  # constant log(D) cancels by moment checks
            z = a*b
            value += z*lo*m**k
            err += (abs(z)*(hi-lo)+(abs(a)+abs(b)+1)*hi)*m**k
    if dual:
        value = -value
    check(value > err)
    div = D**k*S**3
    lo, hi = F(value-err, div), F(value+err, div)
    if dual:
        lo, hi = lo/(12*PI_HI**2), hi/(12*PI_LO**2)
    return root(lo)[0], root(hi)[1]


def quadratic(a, b, c):
    if not a:
        if b:
            yield -c/b, -c/b
        return
    if a < 0:
        a, b, c = -a, -b, -c
    disc = b*b-4*a*c
    if disc >= 0:
        l, r = root(disc)
        yield (-b-r)/(2*a), (-b-l)/(2*a)
        yield (-b+l)/(2*a), (-b+r)/(2*a)


def packet(n, h):
    x, y = load('packet', n, h)
    p = F(h, 2)
    tau, worst, moment = F(0), F(0), F(0)
    plot = []
    for l, r, a, b in reversed(list(zip(x, x[1:], y, y[1:]))):
        moment += (r-l)*((a+b) if not n else ((2*l+r)*a+(l+2*r)*b)/3)
        if h == 4 and F(1,10) <= l <= 100:
            plot.append((l, moment))
        # Linear interpolation of absolute values majorizes absolute interpolation.
        B = (abs(b)-abs(a))/(r-l)
        A = abs(a)-B*l
        const = tau+2*A*r+B*r*r
        crit = quadratic(-(p+2)*B, -2*(p+1)*A, p*const)
        for i, j in [(l,l), (r,r), *crit]:
            s, t = max(i,l), min(j,r)
            if s <= t:
                worst = max(worst, t**h*(const-2*A*s-B*s*s)**2)
        tau = const-2*A*l-B*l*l
    size = norm(x, y, n, False)[1]
    tail = root(worst)[1]
    scale = max(1, size, tail)
    print('  upper: norm', dec(size,12), 'tail', dec(tail,12), 'divisor', dec(scale,12))
    if plot:
        PLOTS.append((('First' if n else 'Area')+'Tail',
                      [(u, v/moment) for u, v in reversed(plot)]))
    return abs(moment)/scale


def integral(l, r, h):
    """Upper bound on integral of u^(-h/2) between positive endpoints."""
    check(0 < l <= r)
    if h == 1:
        return 2*(root(r)[1]-root(l)[0])
    if h == 2:
        return log(r/l)[1]
    if h == 3:
        return 2*(root(1/l)[1]-root(1/r)[0])
    check(h in (4, 6))
    k = h//2-1
    return (1/l**k-1/r**k)/k


def window(n, h):
    x, w = load('window', n, h)
    if not n:
        # Restore exact compensation without changing any plateau near zero.
        area2 = sum((r-l)*(a+b) for l, r, a, b in zip(x, x[1:], w, w[1:]))
        i = w.index(min(w))
        check(1 < i < len(w)-1)
        change = -area2/(x[i+1]-x[i-1])
        w[i] += change
        print('  mean repair: index', i, 'absolute change <=', dec(abs(change),18))
    e = [u**n-v for u, v in zip(x, w)]
    check(e[0] == e[1] == 0)
    bias = peak = F(0)
    for l, r, a, b in zip(x, x[1:], e, e[1:]):
        if abs(b) > peak:
            slope = (abs(b)-(a if b > 0 else -a))/(r-l)
            start = r-(abs(b)-peak)/slope
            check(l <= start < r)
            bias += slope*integral(start, r, h)
            peak = abs(b)
    if n:
        check(peak >= x[-1] and h > 2)
        bias += 2*root(1/peak**(h-2))[1]/(h-2)
    else:
        check(peak >= 1)
    noise = norm(x, w, n, True)[1]
    print('  upper: bias', dec(bias), 'noise', dec(noise), 'sum', dec(bias+noise))
    return bias+noise


def box(r, h):
    p = F(h, 2)
    J = ((r+1)**2*log(r+1)[1]-(r-1)**2*log(r-1)[0])/(2*r)-log(4*r)[0]
    B = r/(r-1)
    K = 2*B*root(J)[1]/PI_LO
    return (p+1)*root(B**2*(K/p)**h, h+2)[1]


def odd(h):
    p = F(h, 2)
    return (p+1)*root((p*PI_HI/2)**4, h+2)[1]/((p-1)*PI_LO)


PLOTS = []


def main():
    print('Fixed m24 witnesses. SHA256 after CRLF to LF. Bounds rounded outwards.')
    rows = []
    for n, h in [(0,1), (0,2), (0,4), (0,6), (1,3), (1,4), (1,6)]:
        lower = packet(n, h)
        reading = window(n, h)
        simple = box(F(RATIOS[h]), h) if not n else odd(h)
        upper = min(simple, reading)
        check(0 < lower < upper)
        rows.append((n,h,lower,upper,simple))
    print('n p lower upper simple gap/upper(%) simple/lower-1(%) ratio2 ratio2/lower-1(%)')
    for n,h,l,u,v in rows:
        extra = ''
        if not n:
            d = box(F(2),h)
            extra = dec(d)+' '+dec(100*(d/l-1),5)
        print(n, F(h,2), dec(l,9,False), dec(u), dec(v), dec(100*(1-l/u),5),
              dec(100*(v/l-1),5), extra or '- -')
    PLOTS.append(('FixedTwo', [(F(h,2),100*(box(F(2),h)/l-1))
                              for n,h,l,u,v in rows if not n]))
    PLOTS.append(('ChosenPair', [(F(h,2),100*(v/l-1))
                                for n,h,l,u,v in rows if not n]))
    for name, data in PLOTS:
        coords = ' '.join(f'({dec(a,7)},{dec(b,7)})' for a,b in data)
        print('\\def\\'+name+'{'+coords+'}')


if __name__ == '__main__':
    stream = io.StringIO()
    with redirect_stdout(stream):
        main()
    proof, sep, coords = stream.getvalue().partition(r'\def')
    for file, expected in [('minimax-proof.txt', proof), ('minimax-data.tex', sep+coords)]:
        path = Path(__file__).with_name(file)
        if path.read_text(encoding='ascii').strip() != expected.strip():
            raise ArithmeticError(f'output differs: {file}')
    print(proof, end='')
    print('All seven enclosures, input digests and both plots agree.')
