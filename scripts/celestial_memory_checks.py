"""Independent checks of the spin-memory note, plus exploratory constants (unregistered).

Sections 1-6 re-derive numbers stated in the note. Sections 7-12 compute constants that
sharpen Sections 6-7 and the known controls for the minimax registration. No signal data.
Run: python -I -B scripts/celestial_memory_checks.py
"""
import mpmath as mp

mp.mp.dps = 30
pi, log, sqrt = mp.pi, mp.log, mp.sqrt


def osc(f, a=0, cut=100):
    """Integral over [a, inf) of a slowly decaying oscillatory integrand."""
    return mp.quad(f, [a, 1, 10, cut]) + mp.quadosc(f, [cut, mp.inf], omega=1)


print("1. Noise constant of 2 I_U - I_2U, equation (10)")
I = osc(lambda x: (4*mp.sin(x) - 2*mp.sin(2*x))**2 / x**3)
print("   integral (quadrature)     ", mp.nstr(I, 15))
print("   36 log 3 - 48 log 2       ", mp.nstr(36*log(3) - 48*log(2), 15))
print("   K                         ", mp.nstr(sqrt(36*log(3) - 48*log(2))/pi, 15))

print("2. Mellin kernel (13) at U = 1: direct quadrature against the closed form")
g = lambda w: (4*mp.sin(w) - 2*mp.sin(2*w)) / (pi*w**2)
for nu in (mp.mpf(0), mp.mpf('0.7'), mp.mpf('3.1'), 2*pi/log(2)):
    direct = mp.quad(lambda w: w**(1j*nu)*g(w), [0, 1, 10]) + mp.quadosc(lambda w: w**(1j*nu)*g(w), [10, mp.inf], omega=1)
    s = -1 + 1j*nu
    closed = 4*log(2)/pi if nu == 0 else (4/pi)*(1 - 2**(-1j*nu))*mp.gamma(s)*mp.sin(pi*s/2)
    print(f"   nu = {mp.nstr(nu, 7):>8}: direct {mp.nstr(direct, 11)}   closed {mp.nstr(closed, 11)}")

print("3. W_U as a Mellin pairing, c = c_T with T = 3, U = 1")
T = mp.mpf(3)
direct = 2*mp.quad(lambda u: T/(pi*(u**2 + T**2)), [-1, 1]) - mp.quad(lambda u: T/(pi*(u**2 + T**2)), [-2, 2])
pairing = mp.quad(lambda w: w*g(w)*mp.e**(-T*w), [0, 1, 10, mp.inf])
print(f"   direct {mp.nstr(direct, 15)}   pairing {mp.nstr(pairing, 15)}")

print("4. Principal sines of Section 5: raw and lifted (lambda = 1)")
for T in (10, 100, 1000):
    a, d, h = mp.mpf(1)/4, mp.mpf(1)/(4*T**2), mp.mpf(1)/(1 + T)**2
    raw = sqrt((a*d - h**2)/(a*(a + d - 2*h)))
    cos_raw = (a - h)/sqrt(a*(a + d - 2*h))
    lifted = sqrt(1 - cos_raw**2/5)
    print(f"   T = {T:5d}: raw {mp.nstr(raw, 10)}  T*raw {mp.nstr(T*raw, 8)}  lifted {mp.nstr(lifted, 10)}  (2/sqrt5 = {mp.nstr(2/sqrt(5), 10)})")

print("5. Magnetic quadrupole: norm three ways, and the normalized loop at pi/3")
B2 = 2*pi*mp.quad(lambda t: 2*(mp.mpf(3)/2*mp.sin(t)**2)**2*mp.sin(t), [0, pi])
print(f"   direct {mp.nstr(B2, 15)}   48 pi/5 {mp.nstr(48*pi/5, 15)}   (1/2)<P2, L(L-2)P2> {mp.nstr(12*4*pi/5, 15)}")
th = pi/3
print(f"   12 pi sin^2 cos / sqrt(48 pi/5) at pi/3 = {mp.nstr(12*pi*mp.sin(th)**2*mp.cos(th)/sqrt(48*pi/5), 12)}")

print("6. U* and E* of Section 7 against direct minimization (M = 1, eps = 1e-6)")
K = sqrt(36*log(3) - 48*log(2))/pi
for p in (mp.mpf('0.5'), 1, 2, 3):
    eps = mp.mpf('1e-6')
    F = lambda U: 2*U**(-p) + K*U*eps
    Us = (2*p/(K*eps))**(1/(p + 1))
    Es = (p + 1)*2**(1/(p + 1))*(K*eps/p)**(p/(p + 1))
    Un = mp.findroot(lambda U: mp.diff(F, U), Us*mp.mpf('1.1'))
    print(f"   p = {mp.nstr(p, 2)}: U* {mp.nstr(Us, 10)} (direct {mp.nstr(Un, 10)}), E* {mp.nstr(Es, 10)} (F(U*) {mp.nstr(F(Us), 10)})")

print("7. Noise constant of W_r = (r I_U - I_rU)/(r - 1): closed form against quadrature")


def K2(r):
    r = mp.mpf(r)
    return 2*r/(pi**2*(r - 1)**2)*((r + 1)**2*log(r + 1) - (r - 1)**2*log(r - 1) - 2*r*log(4*r))


for r in (mp.mpf('1.5'), 2, 3, 4):
    q = osc(lambda x: (2*(r*mp.sin(x) - mp.sin(r*x))/((r - 1)*x))**2/x, cut=80)/pi**2
    print(f"   r = {mp.nstr(r, 3)}: K {mp.nstr(sqrt(K2(r)), 10)} (quadrature {mp.nstr(sqrt(q), 10)}), bias constant r/(r-1) = {mp.nstr(r/(r - 1), 6)}")
r0 = mp.findroot(lambda r: mp.diff(K2, r), 2)
print(f"   K is smallest at r = {mp.nstr(r0, 10)} (K = {mp.nstr(sqrt(K2(r0)), 10)})")

print("8. Best two-window ratio for the total error (p+1)(B M)^(1/(p+1)) (K eps/p)^(p/(p+1))")


def coef(r, p):
    r, p = mp.mpf(r), mp.mpf(p)
    return (p + 1)*(r/(r - 1))**(1/(p + 1))*(sqrt(K2(r))/p)**(p/(p + 1))


for p in (mp.mpf('0.5'), 1, 2, 3):
    start = min((1 + mp.mpf(k)/100 for k in range(2, 3000)), key=lambda r: coef(r, p))
    rs = mp.findroot(lambda r: mp.diff(lambda s: coef(s, p), r), start)
    lower = 2**(-p/(2*(p + 1)))
    print(f"   p = {mp.nstr(p, 2)}: r* {mp.nstr(rs, 6)}, constant {mp.nstr(coef(rs, p), 6)}; r = 2: {mp.nstr(coef(2, p), 6)}"
          f" ({mp.nstr(100*(coef(2, p)/coef(rs, p) - 1), 3)}% above); semicircle lower {mp.nstr(lower, 6)};"
          f" midpoint {mp.nstr((lower + coef(rs, p))/2, 6)}")

print("9. Two-point profiles on [-1, 1] with unit mass: k^2 = ||phi_hat||_H^2")
semi = 4*(mp.quad(lambda w: mp.besselj(1, w)**2/w, [0, 10, 50]) + mp.quadosc(lambda w: mp.besselj(1, w)**2/w, [50, mp.inf], period=pi))
print("   semicircle (2/pi) sqrt(1-u^2): 4 int J1^2/w =", mp.nstr(semi, 10), "(exact 2)")
par = lambda w: w*(3*(mp.sin(w) - w*mp.cos(w))/w**3)**2
print("   parabola (3/4)(1-u^2):        ", mp.nstr(osc(par, cut=50), 10))

print("10. Joint kernel of ratios 2 and 3 at the near-coincidences 3^n ~ 2^m")
s = lambda x: sqrt(abs(1 - mp.power(2, -1j*x))**2 + abs(1 - mp.power(3, -1j*x))**2)
best = 10
for n in range(1, 400):
    m = int(mp.nint(n*log(3)/log(2)))
    depth = 2*abs(mp.sin(pi*(n*log(3)/log(2) - m)))
    if depth < best:
        best = depth
        # Scan the whole gap between the two nearby zeros, then refine around the best point.
        n2, n3 = 2*pi*n/log(2), 2*pi*m/log(3)
        lo, hi = min(n2, n3) - mp.mpf('0.2'), max(n2, n3) + mp.mpf('0.2')
        steps = 2000
        xm = min((lo + (hi - lo)*k/steps for k in range(steps + 1)), key=s)
        step = (hi - lo)/steps
        xm = min((xm + step*(k - 500)/250 for k in range(1001)), key=s)
        lin = 2*pi*abs(log(mp.power(3, n)/mp.power(2, m)))/sqrt(log(2)**2 + log(3)**2)
        print(f"   3^{n}/2^{m} = {mp.nstr(mp.power(3, n)/mp.power(2, m), 9)}: zeros at {mp.nstr(n2, 7)} and {mp.nstr(n3, 7)};"
              f" minimum {mp.nstr(s(xm), 5)} at nu = {mp.nstr(xm, 7)} (leading order {mp.nstr(lin, 5)})")

print("11. First-moment window int_{-U}^{U} u c du: noise constant (no subtraction needed)")
K1 = sqrt(4/pi**2*osc(lambda x: (mp.sin(x) - x*mp.cos(x))**2/x**5, cut=50))
print(f"   K1 = {mp.nstr(K1, 12)}   1/pi = {mp.nstr(1/pi, 12)}")

print("12. Known upper control for the first moment: plain odd window at its best U")
for p in (mp.mpf('1.5'), 2, 3):
    c1 = (p*pi/2)**(2/(p + 1))*(p + 1)/(pi*(p - 1))
    print(f"   p = {mp.nstr(p, 2)}: (p pi/2)^(2/(p+1)) (p+1)/(pi (p-1)) = {mp.nstr(c1, 8)}")
