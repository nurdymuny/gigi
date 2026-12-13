"""Verified derivative and value bounds for an even-pair gap."""

from fractions import Fraction as Q
from pathlib import Path
import sys

from flint import arb

RESEARCH = Path(__file__).resolve().parent.parent
FINITE = RESEARCH / "by-enough-finite-gaps-20261213"
sys.path.append(str(FINITE))
from finite_gaps import adj, exact_dyadic, require  # noqa: E402


def derivative(direct_prime, ap, v, vp, k):
    kv = k*v
    # The positive term is -V* K' V, with K'=-K A' K.
    return direct_prime-adj(vp)*kv-adj(v)*k*vp+adj(v)*k*ap*kv


def exterior_detuning(slope_lower, offset_upper, radius):
    require(slope_lower > 0 and offset_upper >= 0 and radius > 0, "invalid signed derivative bounds")
    floor = (slope_lower*arb(str(radius))-offset_upper).lower()
    require(floor > 0, "detuning fence did not separate both tails from zero")
    return floor


def local_coupling_lower(center_lower, rate_upper, radius, global_lower):
    require(center_lower > 0 and rate_upper >= 0 and radius > 0 and global_lower > 0,
            "invalid coupling bounds")
    local = (center_lower-rate_upper*arb(str(radius))).lower()
    return max(local, global_lower.lower())


def even_gap_lower(detuning, coupling, error):
    require(detuning >= 0 and coupling > 0 and error >= 0, "invalid even-gap bounds")
    return ((detuning**2+4*coupling**2).sqrt()-error).lower()


def witness_gap(windows, counts):
    require(counts == [0, 1, 1, 2], "center inertia did not prove two ordered lowest even levels")
    (a, b), (c, d) = windows
    require(a < b < c < d, "center level brackets are not disjoint and ordered")
    return c-b, d-a


def require_separation(lower, upper, margin):
    diff = exact_dyadic(lower.lower())-Q(upper)
    require(margin >= 0 and diff > margin, "exterior comparison did not exclude both tails")
    return diff
