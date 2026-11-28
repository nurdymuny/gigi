"""Outward enclosures for the exact path integral in Six Shapes, Appendix F.

The independent variable in the middle is theta = log(r/(1-r)).
A Picard box bounds each centre trajectory and the full initial ball.
Taylor's theorem then uses the last coefficient computed on that box;
the initial radius is transported separately by scalar contraction.
Neither a floating-point path trace nor its endpoint enters the bounds.
"""

from contextlib import contextmanager
from flint import arb, arb_poly, arb_series, ctx


ORDER = 10
STEPS = 448
REPORT_BOUNDS = (
    ("winding-one end", "7.367098e-6", "7.367534e-6"),
    ("middle integral", "0.8314237556", "0.8314237623"),
    ("origin end", "6.9143299e-8", "6.9143316e-8"),
    ("full integral", "0.8314311919", "0.8314311989"),
    ("C_*", "0.9905565925", "0.9905565995"),
)


@contextmanager
def series_cap(order):
    original = ctx.cap
    ctx.cap = order
    try:
        yield
    finally:
        ctx.cap = original


def require(proved, reason):
    if not proved:
        raise ArithmeticError(reason)


def horner(coefficients, x):
    out = arb(0)
    for coefficient in reversed(coefficients):
        out = out * x + coefficient
    return out


def winding_end(u, omega, lam, eps):
    """Bracket z(r) by two explicit barriers and integrate the initial sliver."""
    beta = (1 - omega**2) / (3 * omega + 1 / u)
    r_span = arb(0).union(eps)
    r = arb_poly([0, 1])
    for sign in (-1, 1):
        q = arb_poly([omega, -beta, sign])
        residual = 2 - r - q * (1 / u) - q**2 * (1 - r) - r * q * (1 - r) * q.derivative()
        # The constant and linear coefficients vanish as algebraic identities.
        reduced_residual = horner(residual.coeffs()[2:], r_span)
        require(-sign * reduced_residual > 0, "winding barrier has the wrong sign")

    z_span = omega - beta * r_span + arb(0, eps**2)
    z_eps = omega - beta * eps + arb(0, eps**2)
    require(z_span > 0, "winding barrier is not positive")
    # R/r with (z-omega)/r enclosed by -beta +/- r.
    rate = -beta + arb(0, eps) + lam * (2 - u * z_span) - z_span
    rate += lam * r_span * (z_span**2 / 2 - 1)
    return z_eps, eps * rate / (z_span * (1 - r_span))


def jet(r0, z0, u, lam, order):
    """Taylor coefficients of r, z and the integral in logarithmic path time."""
    r_coeff = [r0]
    z_coeff = [z0]
    i_coeff = [arb(0)]
    for n in range(order):
        r = arb_series(r_coeff, prec=order)
        z = arb_series(z_coeff, prec=order)
        y = 1 - r
        x = u - r * z
        dr = r * y
        dz = (2 - r) / z - 1 / u - z * y
        di = y + lam * (x**2 / 2 - y**2) / z
        r_coeff.append(dr[n] / (n + 1))
        z_coeff.append(dz[n] / (n + 1))
        i_coeff.append(di[n] / (n + 1))
    return z_coeff, i_coeff


def move(r0, r1, z0, h, u, lam, order):
    """Enclose one step, with a Picard box, Taylor remainder and contraction."""
    r_box = r0.union(r1)
    require(r_box > 0 and r_box < 1, "step lies outside the path coordinate")
    z_box = arb(z0.mid(), arb(1) / 16)
    require(z_box > 0, "step box crosses z=0")
    time_span = arb(0).union(h)
    f_box = (2 - r_box) / z_box - 1 / u - z_box * (1 - r_box)
    require(z_box.contains_interior(z0 + time_span * f_box), "Picard box does not close")

    # The centre IVP has the same r(t), which is known independently of z.
    z_coeff, i_coeff = jet(r0, z0.mid(), u, lam, order)
    z_rem, i_rem = jet(r_box, z_box, u, lam, order + 1)
    h_rem = h ** (order + 1)
    z_next = horner(z_coeff, h) + h_rem * z_rem[-1]
    integral = horner(i_coeff, h) + h_rem * i_rem[-1]

    # dz/dtheta decreases in z at rate at least one on the whole box.
    require((2 - r_box) / z_box**2 + (1 - r_box) > 1, "contraction not proved")
    dq_dz = lam * (r_box**2 / 2 - (u**2 / 2 - (1 - r_box)**2) / z_box**2)
    rad = z0.rad()
    return z_next + arb(0, (-h).exp() * rad), integral + arb(0, h * abs(dq_dz) * rad)


def origin_end(u, lam, r, z):
    """Close the infinite tail using the original planar equations."""
    y = 1 - r
    x = u - r * z
    require(x < u / 2 and y > 0 and y**2 < arb(1) / 2, "origin tail box not reached")
    # On the exact path x >= 0. The box x <= u/2, y <= y_T is invariant.
    # y^2 <= y_T^2 exp(-u t) and x <= budget exp(-u t).
    budget = abs(x) + y**2 / (1 / u - u)
    radius = lam * (budget**2 / 2 + y**2) / u
    return -r.log() + arb(0, radius)


def certify(order=ORDER, steps=STEPS, bits=128):
    with ctx.workprec(bits), series_cap(order + 1):
        u = 1 / arb(3).sqrt()
        omega = (arb(11).sqrt() - arb(3).sqrt()) / 2
        lam = 6 * omega / 5
        eps = arb(1) / 100000
        h = arb(28) / steps
        z, early = winding_end(u, omega, lam, eps)
        integral = arb(0)
        ratio = (1 - eps) / eps
        r = eps
        for step in range(1, steps + 1):
            next_r = 1 / (1 + ratio * (-step * h).exp())
            z, delta = move(r, next_r, z, h, u, lam, order)
            integral += delta
            r = next_r
        tail = origin_end(u, lam, r, z)

        pi = arb.pi()
        orbit_volume = 8 * pi**2 * arb(2).sqrt() * (1 + u**2)
        orbit_det = arb(128) / 9
        origin_amplitude = u.root(4)**3 / pi.root(4)**9
        speed = omega * (omega**2 + 2).sqrt()
        flux_factor = 2 * pi * (omega * orbit_volume).sqrt() / orbit_det.root(4)
        total = early + integral + tail
        coefficient = flux_factor * origin_amplitude * speed * (-total).exp()
        require(coefficient > arb("0.990555"), "lower rounding boundary not excluded")
        require(coefficient < arb("0.990565"), "upper rounding boundary not excluded")
        return early, integral, tail, total, coefficient


def main():
    with ctx.workprec(128):
        for (label, lo, hi), ball in zip(REPORT_BOUNDS, certify(), strict=True):
            require(arb(lo) < ball < arb(hi), f"reported endpoints are not outward: {label}")
            print(f"{label:17s} [{lo}, {hi}]")
    print("PASS: exact flux coefficient rounds to 0.99056.")


if __name__ == "__main__":
    main()
