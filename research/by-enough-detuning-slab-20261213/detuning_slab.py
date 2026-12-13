"""Same-x gap bounds for a half-turn-even pair and one odd level."""

from fractions import Fraction as Q
from pathlib import Path
import sys

from flint import arb

OLDER = Path(__file__).resolve().parent.parent / "by-enough-finite-gaps-20261213"
sys.path.append(str(OLDER))
from finite_gaps import adj  # noqa: E402
from coupling import block, exact_dyadic, interval, require  # noqa: E402


PAD = Q(1, 10**15)


def centered_projection(coeffs, z, h, rows):
    m0, m1, m2 = coeffs
    cols = list(range(z.nrows()))
    zh = adj(z)
    # Arb's real power can refuse a ball straddling zero; h*h still encloses the square.
    h2 = (h*h).nonnegative_part()
    model = zh*m0*z+(zh*m1*z)*h+(zh*m2*z)*h2
    response = (block(m1, rows, cols)*z)*h+(block(m2, rows, cols)*z)*h2
    return model, response


def adjacent_gaps(d, c, k, rho_plus, rho_minus):
    require(k > 0 and rho_plus >= 0 and rho_minus >= 0, "invalid gap model inputs")
    pad = arb(str(PAD))+rho_plus+rho_minus

    def f(s, a):
        return (s**2+a**2).sqrt()+s

    dl, du = d.lower()/2, d.upper()/2
    kl, ku = k.lower(), k.upper()
    cl, cu = c.lower(), c.upper()
    # f is increasing in both arguments when the coupling is positive.
    gaps = (
        (f(-du, kl)-cu-pad, f(-dl, ku)-cl+pad),
        (f(dl, kl)+cl-pad, f(du, ku)+cu+pad),
    )
    result = [(exact_dyadic(lo.lower()), exact_dyadic(hi.upper())) for lo, hi in gaps]
    require(all(0 < lo <= hi for lo, hi in result), "adjacent gap separation not proved")
    return result


def cluster_hull(t, r, o, d, k, rho_plus, rho_minus):
    midpoint = (t+r)/2
    radius = ((d.abs_upper()/2)**2+k.upper()**2).sqrt()
    pad_even, pad_odd = rho_plus+arb(str(PAD)), rho_minus+arb(str(PAD))
    return (
        exact_dyadic(min((midpoint-radius-pad_even).lower(), (o-pad_odd).lower())),
        exact_dyadic(max((midpoint+radius+pad_even).upper(), (o+pad_odd).upper())),
    )


def count_and_box(hull, n_complement, gauge, mlo, mhi):
    require(n_complement == gauge, "a lower mode outside the proposed cluster was not excluded")
    lo, hi = hull
    require(mlo < lo <= hi < mhi, "cluster window escapes the spectral box")
