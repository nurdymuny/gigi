# flowed equal-time axial variance per component: int dxi/(2 pi) e^{-8 s (xi^2 + u^2)} / (xi^2 + u^2)  vs  erfc(u sqrt(8 s)) / (2u)
import numpy as np
from scipy import integrate, special
for t in (1.5, 3.0, 7.0):
    u = np.sqrt(t)
    for s in (0.0, 1/64, 1/32, 0.1):
        q = integrate.quad(lambda x: np.exp(-8*s*(x*x + u*u)) / (x*x + u*u), -np.inf, np.inf)[0] / (2*np.pi)
        print(f"t={t} s={s:.4f}: quadrature {q:.12f}  formula {special.erfc(u*np.sqrt(8*s))/(2*u):.12f}")
