"""Replay the one-path prefactor in Six Shapes, Appendix F (not an enclosure)."""

import math

from scipy.integrate import solve_ivp


U = 1 / math.sqrt(3)
OMEGA = (math.sqrt(11) - math.sqrt(3)) / 2
LAMBDA = 6 * OMEGA / 5
ORIGIN_AMPLITUDE = U**0.75 / math.pi**2.25
ORBIT_VOLUME = 8 * math.pi**2 * math.sqrt(2) * (1 + U**2)
ORBIT_NORMAL_DET = 128 / 9
FLUX_FACTOR = 2 * math.pi * math.sqrt(OMEGA * ORBIT_VOLUME) / ORBIT_NORMAL_DET**0.25
T_FINAL = 68
RTOL = 4e-14
ATOL = 2e-16
OFFSETS = (1e-4, 1e-5, 1e-6, 1e-7)


def replay(offset):
    """Integrate the renormalized r,z path and its finite action integral."""
    beta2 = (1 - OMEGA**2) / (3 * OMEGA + 1 / U)
    beta3 = (3 * OMEGA * beta2 + 2 * beta2**2) / (4 * OMEGA + 1 / U)
    r1 = -beta2 + LAMBDA * (2 - U * OMEGA) - OMEGA

    def rhs(_tau, state):
        r, z, _ = state
        y = 1 - r
        if r < 0.5:
            # Cancel the constant analytically at the orbit.
            rate = (z - OMEGA) + r * (LAMBDA * (2 - U * z) - z)
            rate += LAMBDA * r**2 * (z**2 / 2 - 1)
        else:
            x = U - r * z
            rate = LAMBDA * (x**2 / 2 - y**2) + z * y
        return r * z * y, 2 - r - z / U - z**2 * y, rate

    initial = (offset, OMEGA - beta2 * offset - beta3 * offset**2, r1 * offset / OMEGA)
    sol = solve_ivp(rhs, (0, T_FINAL), initial, method="DOP853", rtol=RTOL, atol=ATOL)
    r, z, integral = sol.y[:, -1]
    if not sol.success or not (abs(1 - r) < 1e-9 and abs(z - U) < 1e-9):
        raise RuntimeError(f"renormalized path did not reach the origin: {sol.message}")
    endpoint_amplitude = OMEGA * math.sqrt(OMEGA**2 + 2) * ORIGIN_AMPLITUDE
    return integral, FLUX_FACTOR * endpoint_amplitude * math.exp(-integral)


def raw_replay(offset):
    """Cross-check in the original planar variables without subtracting the singularity."""
    def rhs(_tau, state):
        x, y, _ = state
        return y**2 - x / U, (x - U) * y, x**2 / 2 - y**2

    initial = (U - OMEGA * offset, 1 - offset, 0)
    sol = solve_ivp(rhs, (0, T_FINAL), initial, method="DOP853", rtol=RTOL, atol=ATOL)
    x, y, integral = sol.y[:, -1]
    if not sol.success or not (abs(x) + abs(y) < 1e-9):
        raise RuntimeError(f"unrenormalized path did not reach the origin: {sol.message}")
    dx, dy, _ = rhs(0, initial)
    speed = math.sqrt(dx**2 + 2 * dy**2)
    return FLUX_FACTOR * ORIGIN_AMPLITUDE * speed * math.exp(-LAMBDA * integral)


def main():
    print("initial r       integral R            C*")
    rows = []
    for offset in OFFSETS:
        integral, coefficient = replay(offset)
        if not (math.isfinite(integral) and math.isfinite(coefficient) and coefficient > 0):
            raise RuntimeError("nonfinite or nonpositive quadrature")
        rows.append(coefficient)
        print(f"{offset:9.0e}    {integral:.10f}    {coefficient:.10f}")
    if max(rows) - min(rows) >= 2e-9 or f"{rows[-1]:.5f}" != "0.99056":
        raise RuntimeError("refinement did not reproduce the quoted decimal")
    raw = raw_replay(1e-6)
    if not math.isfinite(raw) or abs(raw - rows[-1]) >= 2e-6:
        raise RuntimeError("unrenormalized path disagrees with the renormalized integral")
    print(f"unrenormalized cross-check: {raw:.10f}")
    print("Numerical quadrature only. No enclosure or spectral computation.")


if __name__ == "__main__":
    main()
