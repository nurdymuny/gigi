"""Exact algebra for B.87-B.88. No spectral evaluations or analytic certification."""

from fractions import Fraction as F

import sympy as sy


def same(lhs, rhs):
    difference = sy.cancel(lhs - rhs)
    if difference != 0:
        raise ArithmeticError(difference)


def check_physical():
    l, m, c, a, x = sy.symbols("l m c a X")
    b = a+c
    d, f = 2*x+2*a+a**2, 2*x-2*b+b**2
    same((d-f)**2-8*(d+f), (c**2-4*c)*(a+b)**2-32*x+16*c-4*c**2)
    # Ordered pair: single spin square plus variation of the squared eigenvalue.
    same((1+(l+m-c)**2/(l*l-m*m))/l,
         2*(1-c/l)/(l-m)+c**2/(l*(l*l-m*m)))
    same(1/(l*(l*l-m*m))+1/(m*(m*m-l*l)), -1/(l*m*(l+m)))
    same((1+(l-c)**2/l**2)*(l+c)**2/l,
         2*l+2*c-c**2/l+c**4/l**3)
    same((l+c)**2/l+(l*l-2*c**2)/l, 2*l+2*c-c**2/l)
    # Telescoping edge and the two extremes.
    edge = (-2*a*a/d**2*(2-b-2*x/f)/f-2*b*b/f**2*(2+a-2*x/d)/d
            +2*x/(d*f)*((1+2*a/d)*(1-2*b/f)-1))
    same(edge, 2*a/d**2-2*b/f**2-2*c*(a*b*(a*a+b*b-4*c+4*x+8)+2*c*x)/(d*d*f*f))
    same(-4*a+4*a*a/b, -4*a*c/b)
    v, w = 2+a, a+c
    extreme = 1+(w*w-2*c*c)/(a*v)-2*(w+v+c)**2/(v*(v*v-w*w))
    same((extreme+c)*a*v*(2-c)*(2+2*a+c),
         -c*c*(2*a**3+a*a*c+10*a*a+2*a*c+14*a-c*c+4))
    u = sy.symbols("u")
    same(sy.series(2*sy.sqrt(1+u)*(u**3-3*u*u-4*u+16),u,0,2).removeO(), 32+8*u)


def check_centre():
    v, h, e, y = sy.symbols("v h e Y")
    def d(t):
        return y-e-y*(1-e)*t**2
    coeff = 1 + sum(y*(1-(v+j*h)**2)/(d(v)-d(v+2*j*h)) for j in (-1, 1))
    same(2*(1-e)*coeff, 1-2*e-1/(v*v-h*h))
    # Tied link: per endpoint, two b times the derivative with respect to d.
    same(2*(1-e)*(y/2)*(-1/(y*(1-e))), -1)
    same(y*e*(v**2-(v+2*h)**2)/(d(v)-d(v+2*h)), -e/(1-e))
    t = sy.symbols("t")
    root = sy.sqrt(1+t)
    f = 1/(root*(1+root))
    same(f+t*sy.diff(f,t), 1/(2*root**3))


def check_scalar():
    v, c, d, e, h, z, x = sy.symbols("v C D e h z x", positive=True)
    root = sy.sqrt(c-d*v*v)
    s = root/v
    same(sy.diff((s**3/3+d*s)/c**2,v), -1/(root*v**4))
    primitive = (1-2*e)*sy.atan(v*sy.sqrt(d)/root)/sy.sqrt(d)+root/(c*v)
    same(sy.diff(primitive,v), (1-2*e-v**-2)/root)
    u = 1-2*h
    same(sy.series((u-1/u)/h+2*(1+(1-h)**-2),h,0,2).removeO(), 0)
    same(sy.series(2*(1-2*z*h-(1-h)**-2)/(1+z-z*h),h,0,2).removeO(), -4*h)
    same(1-z*h+z*z+z*(1-z*h)*(2-h), (1+z-z*h)**2)
    same(sy.diff(sy.atan(x*v)/x, v).subs(v,1), 1/(1+x*x))
    a = (1-2*x*x)/(1-x*x)**sy.Rational(3,2)
    same(sy.series(1-a,x,0,6).removeO(), x*x/2+9*x**4/8)
    beta = ((2*x**4+2*x*x-1)*sy.acos(x)/sy.sqrt(1-x*x)-x*(2*x**4+1))/(4*(1-x*x))
    same(sy.series(beta,x,0,5).removeO(), -sy.pi/8+sy.pi*x*x/16-x**3/3+25*sy.pi*x**4/64)
    same(16+9-25, 0)


def check_first_block():
    e, x, a = sy.symbols("e x a")
    H, c, w = 2+e, 2*e, 3*e
    d = e*H
    axial = e/H**2+2*(H**2-8)/(e*H**3)-(H+1)**2*e**2/H**5
    transverse = ((2+e/2)/H**2+(H**2-2*c**2)/(2*H**3)
                  -(2*H+c)**2*e/H**5-(H+w+c)**2/(H**2*w*(H+w))
                  +1/(2*w)+(w**2-2*c**2)/(2*w*d))
    num = -32+80*e+544*e**2+533*e**3+157*e**4+14*e**5
    same(e**2*axial-transverse+sy.Rational(1,3), e*num/(3*H**5*(2*e+1)))
    # Keep arctan(2*x) as a free letter a and separate the beta term.
    delta = (sy.pi/2-a-2*x/(1+4*x*x))/4
    profile = -x*(sy.pi/2-a)/4-(16*x**4-52*x*x-24)/(24*(1+4*x*x)**2)
    term = (1-x*x/2)*a/(2*x)+x*x*(11+4*x*x)/(6*(1+4*x*x)**2)
    same(-2*(delta-sy.pi/8)/x-profile, term+sy.pi*x/8)
    b = (2*e**2+2*e-1)*(1-e)**(-sy.Rational(3,2))
    same(sy.series(b,e,0,3).removeO(), -1+e/2+25*e**2/8)
    r = F(3,250)
    assert (32+80*r+544*r**2+533*r**3+157*r**4+14*r**5) < 3*(2-r)**5*(1-2*r)/2
    assert (F(16,5)+F(2,3))/(1-4*r)+(84+176*r)/(6*(1-4*r)**2) < 21
    assert F(25,8)+4*r*(3-2*r)/(1-r)**2 < 4
    assert 1/(6*(1-r)) < F(17,100)
    assert F(22,7)*F(11,100)+((F(1,2)+4*r)*(1+F(17,100)*r)+F(17,100)+(1+2*r)/(1-r))/2 < F(3,2)
    assert F(1,6)+(3+3*r/8+(4+r)**3/(16*(1-4*r-r*r)))/6 < F(3,2)
    assert (4+r)/(24*(1-4*r-r*r)) < F(1,4)
    assert 1/(12*F(7,10)**5) < F(1,2)
    assert F(1,2)+21*r+F(3,2)+3 < 6
    assert r*(F(4,9)+6*r)**2 < F(57,1000)**2


def check_budget():
    # e^331 > 1024*10^140, using a lower Taylor sum for exp(1).
    exp_lower = sum(F(1, int(sy.factorial(k))) for k in range(9))
    assert exp_lower**331 > 1024*10**140
    loss = F(1,10**70)*(F(1,100)+10**60*332**2)
    assert loss < F(2, 10**5)
    assert F(1,2)+loss < F(501,1000) < F(199956,100000)
    c0, a, u, b = F(4255,10000), F(17,36), F(11,100), F(3,250)
    assert 13*F(355,113)/96 < c0
    assert a*u+F(47,96)*b < F(13*3,96)
    assert c0**2+c0*a*u+a*a*b < (F(475,1000)-F(105,100)*b-6*u*b)**2
    exp_partial = sum(F(1067,100)**k / int(sy.factorial(k)) for k in range(33))
    assert exp_partial > F(128000,3)
    assert (F(13,10)*F(1067,100))**2*b < F(15234,10000)**2
    assert 47500+152340+66+44 == 199950 < 199956
    assert (F(10**155,1024*10**140))**14 >= F(3,250)*10**140
    assert F(3202*10004*10001,6) < 10**13
    assert 8*(1+1024+2+1024) < 10**5
    assert 24*10**4*10**(5*5) < 10**32


if __name__ == "__main__":
    for group in (check_physical, check_centre, check_scalar, check_first_block, check_budget):
        group()
        print(group.__name__, "OK")
