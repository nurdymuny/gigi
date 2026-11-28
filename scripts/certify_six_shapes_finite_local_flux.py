"""Outward arithmetic for the common-domain local-flux proof at g=1e-20."""

from flint import arb, ctx

from certify_six_shapes_finite_cut_action import enclose_midpoint_bracket, spectral_budgets
from certify_six_shapes_prefactor import (
    certify,
    move,
    require,
    series_cap,
    winding_end,
)


def well_and_launch(u, g, h):
    E = arb("4e-4")
    r = E / u.sqrt()
    dg = 3 * (2 * r + r**2)
    require(3 / (1 - dg) < 4, "normal metric inverse")
    perturbation = (24 * r + 6 * r**2) / u**2 + 4 * r**2 + 20 * r * E / u.sqrt() + 6 * E**2 / u
    require(perturbation < arb(".05"), "well phase contraction")
    require(arb(".05") * 4 + arb("1.05") * (arb(".1") / arb(".95"))**2 < arb(".3"),
            "well phase Hessian")
    require(u - 1600 * arb("5e-5") > arb(".45"), "complex backwards contraction")
    require(6 * (arb(3000) + 20 * arb("5e-5")) / 2 + 20 * arb("4.3") / 2 + 4 < 10**4,
            "local transport coefficient")
    require(6 * arb("3.125e9") * arb("1.001") + arb(62500)**2 * arb("1.001") + 20 * 62500 < 10**11,
            "local Laplacian of the amplitude")
    require(2 * 500 * (32 * g)**3 / h + 2 * arb("5e4") * 32 * g + arb("40") * 32 * g < arb("4e-13"),
            "well normalization")
    require((arb(4) / arb(".14"))**arb("4.5") * (-arb(".14") * 32**2).exp() < arb("1e-50"),
            "well normalization tail")
    require(h * (arb("5e10") + 16) < arb("6e-30"), "well quasimode residual")
    core = arb("1e-12") + arb("1e4") * arb("2.5e-27") * arb("18.01").exp() / arb(".005")
    require(core < arb("5e-12"), "core amplitude")
    require(u - 1600 * arb("1e-7") - arb(7) / 18 > arb(".15"), "launch clock drift")
    require((arb("1e-7") / (3 * g)).log() / arb(".15") < 210, "launch mean exit time")
    anchor = 1 / arb(2)**23 / 10
    launch_wall = (arb("1e-7")**2 - anchor**2) / (100 * h) - arb("1e15")
    require(launch_wall / 2 - arb("9e9") > arb("1e20"), "launch wall suppression")
    require(arb(2).log() * (arb("1e16") / 420 - 1) / 2 - arb("9e9") > arb("1e12"),
            "launch survival suppression")
    require((core + 210 * arb("1e-28")) / (1 - 210 * arb("1e-28")) < arb("1e-10"),
            "launch ratio")


def inward_endpoints(u, omega):
    r = arb("1e-5")
    z, _ = winding_end(u, omega, 6 * omega / 5, r)
    ratio = (1 - r) / r
    theta = arb(0)
    for end in (arb(".468"), arb(".469"), arb(".470"), arb(".471")):
        target = ((end / (1 - end)) * ratio).log()
        count = 192 if theta == 0 else 1
        step = (target - theta) / count
        for j in range(1, count + 1):
            next_r = end if j == count else 1 / (1 + ratio * (-theta - j * step).exp())
            z, _ = move(r, next_r, z, step, u, 6 * omega / 5, 10)
            r = next_r
        x = u - r * z
        if end == arb(".468"):
            require(r * z / u - 2 * (1 - r)**2 > arb(".03"), "origin path Hessian determinant")
            require(x < u / 2, "origin path decay")
        if end == arb(".471"):
            require(x > arb(".21"), "winding transport polar inverse")
        theta = target


def winding_transport(u, h, wall):
    x = arb("2e-13")
    Z, R = 65001 * x, arb("6.6") * x
    D = 125 * Z
    require(Z < arb("1e-5"), "long characteristic radius")
    require(arb("6.5") * x + 63 * Z**2 < R, "characteristic residual")
    require(63 * Z**2 + D * 10000 * R < arb("1.5") * x, "stationary fixed point maps inward")
    eps = 2 * D * 10000 + (D * 10000)**2 + 130 * R * 10**8
    require(eps < arb(".06"), "long characteristic contraction")
    mix = D * (50001 + 50000) + D**2 * 50001 * 10000 + 130 * R * 50001 * 10000
    require(mix / (1 - eps) < arb(".27"), "perturbed endpoint response")
    end = 2 * D * 50001 * 5 + D**2 * 50001**2 + 130 * R * 50001**2
    require(end + (1 + eps) * arb(".27")**2 < arb("1.4"), "endpoint phase Hessian")
    require(2 * Z + arb("2.25") * arb("1.4") + 3 * 13 * Z * 25 + (5 + D) * R * 20 < 4,
            "Cartesian phase Hessian")
    require(1 + 42 * (18 + 8 * Z) < 1000, "Hessian-driven logarithmic amplitude transport")
    grad = arb("1.5e16")
    lap = 9 * (arb("2.25") * 2 * 10**29 + 20 * 10**16)
    require(h * ((lap + grad**2) / 2 + 16) + arb("1e-29") < arb("2e-8"), "winding reaction")
    require(arb(".57") - 2 * 10**9 * (arb("1e-11") + h * grad) - h * 4 * 10**19 / 2 > arb(".5"),
            "winding clock")
    require((50 - 21)**2 / (2 * h * 4 * 10**18 * 100) > 10**22, "winding survival")
    require(10**21 * h * 4 * 10**18 < 1, "far cap clock barrier")
    require(50 + h * grad**2 / 2 < 51, "side action barrier")
    capture = arb("1.4e-27")
    dist = (capture / arb(".57")).sqrt()
    require((arb("6.6") * arb("8e-15"))**2 / 2 < capture, "true-phase trial defect")
    require(arb("1.42") * dist < arb("7.1e-14"), "true-phase capture radius")
    require(((185 * dist**2 + capture / 2) / u).sqrt() < arb("2e-12"), "wrong branch in launch chart")
    require(wall > 0 and arb(".57") * (arb("8e-15") / arb("1.42"))**2 > wall, "side action penalty")
    loss = wall / (4 * h) - arb("9e9") - 2550
    require(loss > arb("3e10"), "weighted side exit survives bulk loss")
    require((arb("1e-10") + 42 * arb("2e-8")) / (1 - 42 * arb("2e-8")) < arb("8e-6"),
            "central winding amplitude")
    require((1 / arb(2)**23) / 10 > (-50 * u).exp() + arb("1e-9"), "origin collar arrival")
    require((arb("1e-9")**2 - arb("5.01e-15")**2) / (1000 * h) - 1 > arb("9e18"),
            "origin moving-ball exit")


def integral(u, h):
    R = arb("2e-19")
    cubic = arb("1.4") * arb("1.000001")**3 / (6 * arb("2e-13"))
    require(arb(".57") * arb("3.4e-15")**2 > arb("6e-30"), "narrow exterior action penalty")
    require(arb("1.42") * arb("3.4e-15") + 30 * arb("3.4e-15")**2 < arb("5e-15"),
            "narrow cut chart radius")
    require(arb("6e-30") / h - arb("1.8e10") > arb("4e10"), "narrow exterior flux")
    require(u / 2 - cubic * arb("5e-15") > arb(".22"), "quadratic annulus")
    require(cubic * R**3 / h < arb("9.4e-5"), "central phase remainder")
    L = arb("1.01e16")
    require(L**2 * h / arb(".08") < arb("1.3e-7") and L * R < arb(".0021"), "amplitude variation")
    require(arb(2).sqrt() * arb(".468") * arb(".531") * u > arb(".20"), "axial normal speed")
    require(arb("9.2") * arb(".41").exp() < 17, "normal derivative comparison")
    eo, ew = arb("6.7e-6"), arb("8e-6")
    err = (1 + eo) * (1 + ew) - 1 + 17 * (eo + ew + 2 * eo * ew) / arb(".4") + arb("1e-14")
    require(err < arb(".00065"), "Wronskian relative error")
    window = arb(".0021") + arb("9.4e-5")
    main_tail = 128 * arb(40)**arb("2.5") * (-arb(40)).exp()
    rare_tail = (-arb("3e10") + 20).exp()
    gauss_tail = (arb(4) / arb(".14"))**arb("2.5") * (-arb(".14") * R**2 / h).exp()
    require(main_tail + rare_tail < arb("1e-11") and gauss_tail < arb("1e-18"), "annulus bound")
    lo = (1 - err) * (-window).exp() * (1 - arb("1e-8")) * (1 - gauss_tail) - main_tail - rare_tail
    hi = (1 + err) * window.exp() * (1 + arb("1e-8")) + main_tail + rare_tail
    require(lo > arb(".99717") and hi < arb("1.00284"), "common local flux factor")


def main():
    with ctx.workprec(160), series_cap(11):
        u = 1 / arb(3).sqrt()
        omega = (arb(11).sqrt() - arb(3).sqrt()) / 2
        g, h = arb("1e-20"), arb("1e-40")
        well_and_launch(u, g, h)
        enclose_midpoint_bracket(u, omega)
        inward_endpoints(u, omega)
        winding_transport(u, h, arb("1.7e-29"))
        try:
            winding_transport(u, h, arb("3e-30"))
        except ArithmeticError as exc:
            require(str(exc) == "weighted side exit survives bulk loss", "wrong failure on weak wall")
        else:
            raise ArithmeticError("weak wall passed")
        integral(u, h)
        spectral_budgets(u, omega)
        coeff = certify(bits=160)[-1]
        gap_lo, gap_hi = arb(".9969") * coeff, arb("1.0031") * coeff
        width_scale = 12 * coeff / (5 * arb(3).sqrt())
        width_lo, width_hi = arb(".9968") * width_scale, arb("1.0032") * width_scale
        require(gap_lo > arb(".98748") and gap_hi < arb(".99363"), "outward gap endpoints")
        require(width_lo > arb("1.368") and width_hi < arb("1.377"), "outward width endpoints")
        print("PASS: common-domain launch, transport, derivative, and flux budgets.")
        print("PASS: a weakened side action does not pass the flux gate.")
        print("Gap / T_h is in (0.98748, 0.99363).")
        print("Handoff width / (h T_h) is in (1.368, 1.377).")


if __name__ == "__main__":
    main()
