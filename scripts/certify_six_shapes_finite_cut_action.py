"""Outward arithmetic for the finite-cut action proof, not a spectral run."""

from flint import arb, ctx

from certify_six_shapes_prefactor import move, require, series_cap, winding_end


def W(x, y, u):
    return x**2 / (2 * u) + (u - x) * y**2


def enclose_midpoint_bracket(u, omega):
    lo, hi = arb(".468"), arb(".469")
    lam = 6 * omega / 5
    eps = arb("1e-5")
    count = 192
    order = 10
    z, _ = winding_end(u, omega, lam, eps)
    ratio = (1 - eps) / eps
    step = ((lo / (1 - lo)) * ratio).log() / count
    r = eps
    for k in range(1, count + 1):
        next_r = lo if k == count else 1 / (1 + ratio * (-k * step).exp())
        z, _ = move(r, next_r, z, step, u, lam, order)
        r = next_r
    left = W(u - lo * z, 1 - lo, u)
    bridge = ((hi / (1 - hi)) / (lo / (1 - lo))).log()
    z, _ = move(lo, hi, z, bridge, u, lam, order)
    right = W(u - hi * z, 1 - hi, u)
    require(left > u / 4 and right < u / 4, "cut bracket has no sign change")
    return left, right


def budgets(u, omega, radius, contraction):
    h = arb("1e-40")
    target = arb("6e-28")
    require(u - radius > contraction, "transverse contraction lost")
    require(contraction * radius**2 > target, "controlled path can leave the tube")
    require(2 * arb(".46") * arb(".53") * u > arb(".28"), "correct cap drop")
    require(max(W(2 * u, arb(2), u), W(u + 1, arb(2), u)) < -1, "wrong cap is not below zero")
    require(40 * radius + target / 2 < arb(".00028"), "cap return not excluded")
    require(240 * radius + target / 2 < u / 4, "wrong branch can return via the well")
    require(arb(2).sqrt() * arb(".46") * arb(".53") * u > arb(".19"), "cut speed")
    require(arb("1.42") * radius + 30 * radius**2 < arb("5e-14"), "midpoint chart not reached")
    require(omega < 1 and u < omega, "both branches must start inside the trapping wedge")
    require(6 * u / 5 > u, "diagonal normal block has no margin")
    require(2 * arb(2).sqrt() > arb("1.5").sqrt(), "wrong-branch block can change sign")
    require(3 * (arb(".04") / u)**2 < u / 2 - arb(".24"), "Dirichlet domain contains the other well")
    require(arb(3).sqrt() * (20 + 2 * arb(2).sqrt()) < 40, "singular-value defect budget")
    require(4 * (1 - arb(2).sqrt() / 4)**2 > arb("1.25"), "exterior coercivity budget")
    require(arb(15) / 24 > arb(".24"), "Dirichlet support radius")
    require(arb("1e8") * arb("2e-6") / 2 > 60, "bulk Agmon weight does not absorb tilt and energy")
    require((1 + arb(".24") / (arb("1e8") * h)).log() < 73, "bulk weight conversion")
    require(target / h - arb("4.2e12") > arb("1e12"), "exterior tail does not beat coarse losses")
    require(target / h - arb("1.8e10") > arb("5e12"), "exterior tail does not beat improved losses")
    require(arb(".36") - u / 2 > arb(".07"), "quadratic projection exponent not separated")


def spectral_budgets(u, omega):
    h = arb("1e-40")
    rho = arb("1e-12")
    nu = rho**2 / 9800
    a = arb(5) / 6
    require(40 / u < 70, "distance-to-well conversion")
    require(nu / (2 * h) - 50 > 10**11, "exterior fails min-max separation")
    require(2 * u - omega > arb(".36") and omega / 2 > arb(".36"), "oscillator separation")
    require((1 + 4 * rho)**9 < 1 + 40 * rho, "normal chart Jacobian")
    require((1 - 4 * rho)**9 > 1 - 40 * rho, "normal chart inverse Jacobian")
    require(9 * h / (2 * u * rho**2) < arb(".01"), "normal trial mass")
    require(200 * rho * 7 + 10 * rho + 24 * h / rho**2 < arb("1e-8"), "energy precision")
    require(arb(".18") - arb("1e-8") > arb(".17"), "projection separation")
    require(35 * 112 * h / nu + 10 * rho + 288 * 112 * h + 201 * h < arb("1e-8"),
            "tilt compression")
    require((arb("57.17")).sqrt() / arb(".17") < 50, "outside-pair reduced resolvent")
    require(2 * 50 * 34 * arb(57).sqrt() < 10**5, "weight derivative resolvent term")
    epsilon = arb("1e-8")
    require(6 * a * epsilon + 2 * epsilon < arb("9e-8"), "weight derivative precision")
    require((2 * epsilon + arb("1e-10")) / a < arb("3e-8"), "balanced tilt window")
    assert (arb(".18") + u / 4) - u / 2 > arb(".03")
    assert 18 * 16**8 < arb(30).exp()

    # Conditional propagation only. The local 0.3% tail input is not
    # established by this script.
    local = arb(".003")
    tilt = 10 * arb("3e-8")
    weight_ratio = epsilon * 6
    slope_ratio = arb("1e-7") / (2 * a * 3 / 16)
    lo = (1 - local) * (-tilt).exp() * (1 - weight_ratio) - arb("1e-10")
    hi = (1 + local) * tilt.exp() * (1 + weight_ratio) + arb("1e-10")
    require(lo > arb(".9969") and hi < arb("1.0031"), "conditional gap factor")
    require(lo / (1 + slope_ratio) > arb(".9968") and hi / (1 - slope_ratio) < arb("1.0032"),
            "conditional width factor")


def minimum_gap_budgets(u, *, pair_multiplier=4):
    h = arb("1e-40")
    a = arb(5) / 6
    epsilon = arb("1e-8")
    slope_error = 2 * (a + 1) * epsilon
    shift = slope_error / (2 * a)
    weight_rate = 2 * a * 3 / 16 - arb("1e-7")
    require(a / 2 > slope_error and weight_rate > 0, "minimum is interior to the weight band")
    require(shift < arb("2.21e-8"), "minimum weight localization")

    gap_cap = arb("1e-12")
    require(arb(3).log() + arb("18e9") - u / (2 * h) < gap_cap.log(), "gap cap on the weight band")
    q01 = a * (arb(3) / 16 - 3 * epsilon).sqrt() - epsilon
    require(q01 > arb(".36"), "within-pair source matrix element")
    require(arb("57.17") / arb(".17") < 400, "form resolvent norm")
    z_terms = 4 * h * (64 + 288 * 112 * h)
    require(4 * 400 * 34**2 * 57 + z_terms < 2 * 10**8, "exterior gap curvature remainder")
    require(pair_multiplier * q01**2 / gap_cap > 2 * 10**8, "positive minimum-gap curvature")

    log_drop = slope_error**2 / (4 * a * weight_rate)
    require(log_drop < arb("1.3e-15"), "relative gap drop")
    require(arb(".9969") * arb(".9905565925") * (1 - arb("1.3e-15")) > arb(".98748"),
            "absolute lower gap endpoint")
    source_shift = shift * (4 * log_drop).exp() * arb(".99363") / (weight_rate * arb("1.368"))
    require(source_shift < arb("5.2e-8"), "minimum source displacement relative to handoff width")


def main():
    with ctx.workprec(128), series_cap(11):
        u = 1 / arb(3).sqrt()
        omega = (arb(11).sqrt() - arb(3).sqrt()) / 2
        left, right = enclose_midpoint_bracket(u, omega)
        budgets(u, omega, arb("3.4e-14"), arb(".57"))
        for label, radius, contraction in (
            ("no transverse contraction", "3.4e-14", "0"),
            ("insufficient tube radius", "3.2e-14", ".57"),
        ):
            try:
                budgets(u, omega, arb(radius), arb(contraction))
            except ArithmeticError as exc:
                require(str(exc) == "controlled path can leave the tube", label)
            else:
                raise ArithmeticError(f"bad control passed: {label}")
        spectral_budgets(u, omega)
        minimum_gap_budgets(u)
        try:
            minimum_gap_budgets(u, pair_multiplier=0)
        except ArithmeticError as exc:
            require(str(exc) == "positive minimum-gap curvature", "wrong failure without within-pair term")
        else:
            raise ArithmeticError("convexity passed without the within-pair term")
        print(f"W(.468) = {left}; W(.469) = {right}; midpoint level = {u / 4}")
        print("PASS: full-cut action, cap, flux-tail, and projection-scale budgets.")
        print("PASS: removing transverse contraction or reducing the tube fails the gate.")
        print("PASS: spectral separation and weight-slope budgets; local flux remains an input.")
        print("PASS: unique minimum within 2.2e-8 of half weight, relative gap drop below 1.3e-15.")
        print("PASS: removing the positive within-pair term fails the convexity gate.")


if __name__ == "__main__":
    main()
