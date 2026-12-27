"""Exact finite-lattice test of the signed comparison D.11 of The Lowest Note, for the lattice Hamiltonian (D.22)

    H(z) = z^2 T + z^-2 W,   T = sum_e a_e J_e^2,   W = sum_p b_p (1 - tr U_p / 2),   SU(2), Gauss law, no charges.

D.11 asks, for s in [tau/2, tau], that int_s^{2s} C_z(u) du >= -c(z) int_s^{2s} V_z(u) du - s b(z), with C the Gibbs
covariance of dH/dz with H and V the energy variance. Only the energy-diagonal part of dH/dz enters, and its diagonal
elements are the level slopes E_k'(z) (Hellmann-Feynman), so exactly
    int_s^{2s} C du = <E'>_s - <E'>_{2s},      int_s^{2s} V du = <E>_s - <E>_{2s}.
c_min(z) (with b = 0) = max_s [-(<E'>_s - <E'>_{2s}) / (<E>_s - <E>_{2s})]_+ ;  b_min(z) (with c = 0) = max_s [-(...)/s]_+ .
A(g) = int_0^g c_min dz is the quantity D.11 needs at most log 2, uniformly in the lattice.

Stage 1, one plaquette: gauge-invariant states are class functions of the face holonomy; T acts as (sum_e a_e) J^2.
Stage 2, a bouquet of n plaquettes meeting only at the root (the cell family of D.14-D.16): each cell decomposes by its
spin L under the root conjugation, a radial problem on SU(2) = S^3 in the Gegenbauer basis sin^L C_n^(L+1)(cos th), with
J^2 = j(j+1), j = (n+L)/2, and cos th tridiagonal; the global singlet couples the cells' L.
Units: a = 1, b = 2 per cell gives the harmonic frequency sqrt(ab/2) = 1, so the free singlet gaps of one plaquette are
2, 4, 6, ...
Usage:  python3 -I lowest_note_d11_lattice.py stage1|stage2
"""
import sys, math
import numpy as np
from scipy.linalg import eigh_tridiagonal

NB = 700                                     # radial basis size per L

def cell_sector(z, L, a=1.0, b=2.0, nb=NB, nlev=40):
    """Levels and slopes dE/dz of one cell in conjugation-spin sector L (radial problem), lowest nlev."""
    n = np.arange(nb); j = (n + L) / 2.0; lam = L + 1.0
    al = 0.5 * np.sqrt(n[1:] * (n[1:] + 2 * lam - 1) / ((n[1:] + lam - 1) * (n[1:] + lam)))   # cos(th) in the orthonormal basis
    J2 = j * (j + 1)
    d = z * z * a * J2 + b / (z * z); e = -(b / (z * z)) * al
    w, v = eigh_tridiagonal(d, e, select="i", select_range=(0, nlev - 1))
    dHd = 2 * z * a * J2 - 2 * b / z ** 3                                                   # diagonal of dH/dz
    dHe = 2 * b / z ** 3 * al                                                               # off-diagonal of dH/dz
    slopes = np.einsum("ik,i,ik->k", v, dHd, v) + 2 * np.einsum("ik,i,ik->k", v[:-1], dHe, v[1:])
    return w, slopes

def d11_constants(levels, slopes, mult, taus):
    """c_min and b_min of D.11 for each tau, from a level list (ground first) with slopes and multiplicities."""
    e = levels - levels[0]; out = {}
    for tau in taus:
        cmax = bmax = 0.0
        for s in np.linspace(tau / 2, tau, 41):
            def avg(u):
                wgt = mult[1:] * np.exp(-u * e[1:]); W = 1 + np.sum(wgt)
                return np.sum(wgt * e[1:]) / W, np.sum(wgt * (slopes[1:] - slopes[0])) / W
            E1, P1 = avg(s); E2, P2 = avg(2 * s)
            dE, dP = E1 - E2, P1 - P2
            if dE > 0: cmax = max(cmax, -dP / dE)
            bmax = max(bmax, -dP / s)
        out[tau] = (max(cmax, 0.0), max(bmax, 0.0))
    return out

def stage1():
    taus = (2.0, 20.0)
    zs = np.array([0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5, 2.0])
    print("one plaquette (a = 1, b = 2): free singlet gaps 2, 4, 6")
    print("   z      gap1     gap2     -dlog(gap1)/dz   c_min(tau=2)  c_min(tau=20)  b_min(tau=2)  b_min(tau=20)")
    cs = []
    for z in zs:
        w, sl = cell_sector(z, 0)
        con = d11_constants(w, sl, np.ones(len(w)), taus)
        g1, g2 = w[1] - w[0], w[2] - w[0]; comp = -(sl[1] - sl[0]) / g1
        cs.append(con[20.0][0])
        print(f"   {z:<5g}  {g1:.5f}  {g2:.5f}   {comp:+.5f}        {con[2.0][0]:.5f}       {con[20.0][0]:.5f}       {con[2.0][1]:.2e}     {con[20.0][1]:.2e}")
    zz = np.concatenate([[0.0], zs]); cc = np.concatenate([[0.0], cs])
    A = np.concatenate([[0.0], np.cumsum(0.5 * (cc[1:] + cc[:-1]) * np.diff(zz))])
    print("   A(g) = int_0^g c_min(tau=20):", ", ".join(f"g={g:g}: {a:.4f}" for g, a in zip(zz[1:], A[1:])), "(D.11 needs <= log 2 = 0.693)")

def bouquet_levels(z, n, Lmax=6, ecut=9.0, a=1.0, b=2.0):
    """Singlet levels of n identical cells meeting at the root, up to ground + ecut: (energies, slopes, multiplicities)."""
    cell = []
    E0, S0 = None, None
    for L in range(Lmax + 1):
        w, sl = cell_sector(z, L, a, b, nlev=12)
        if L == 0: E0, S0 = w[0], sl[0]
        for k in range(len(w)): cell.append((w[k], sl[k], L))
    cell = [(e - E0, s - S0, L) for e, s, L in cell if e - E0 <= ecut + 1e-12]
    states = {(0.0, 0.0, 0): 1.0}                      # (energy, slope, total spin) -> multiplicity
    for _ in range(n):
        new = {}
        for (e, s, S), m in states.items():
            for (ec, sc, L) in cell:
                if e + ec > ecut + 1e-12: continue
                for S2 in range(abs(S - L), S + L + 1):
                    key = (round(e + ec, 11), round(s + sc, 11), S2)
                    new[key] = new.get(key, 0.0) + m
        states = new
    sing = sorted((e, s, m) for (e, s, S), m in states.items() if S == 0)
    return np.array([x[0] for x in sing]), np.array([x[1] for x in sing]), np.array([x[2] for x in sing])

def stage2():
    taus = (2.0, 20.0)
    print("bouquet of n identical plaquettes at the root (cell family): singlet sector")
    for z in (0.1, 0.3, 0.5, 0.8):
        row = []
        for n in (1, 2, 3, 4, 6, 8, 12):
            e, s, m = bouquet_levels(z, n)
            con = d11_constants(e, s, m, taus)
            row.append(f"n={n}: gap {e[1]:.4f} (x{m[1]:g}), c {con[20.0][0]:.4f}/{con[2.0][0]:.4f}")
        print(f"   z = {z}: " + ";  ".join(row))

def stage2b():
    """The drifting width of Theorem D.16 in this language: one cell at coupling lam*z. Its D.11 rate is lam*c1(lam*z),
    so A_lam(g) = A_1(lam*g) (change of variables). Low-temperature rate of the cell's radial singlet gap."""
    w = np.linspace(0.0, 3.0, 601); G = []
    for u in w:
        if u == 0: G.append(2.0); continue
        e, s = cell_sector(u, 0, nlev=2); G.append(e[1] - e[0])
    G = np.array(G); A1 = np.maximum.accumulate(np.log(2.0 / G))     # A_1(u) = max compression reached up to u
    print(f"one cell: radial gap minimum {G.min():.5f} at z = {w[G.argmin()]:.3f}; A_1(infinity) = {A1[-1]:.4f}")
    for lam in (1, 4, 16, 64, 256):
        row = [f"g={g:g}: {np.interp(lam * g, w, A1):.4f}" for g in (0.005, 0.02, 0.05, 0.1, 0.3)]
        print(f"   lam = {lam:>3}: A_lam(g) = " + ", ".join(row))
    print("   sup over lam of A_lam(g) stays at A_1(infinity) for every g > 0: no cutoff-uniform integrable c exists (D.16).")

def explicit():
    """The same constants at the explicit time tau = 40 log 2 of Proposition D.8 (lowest free frequency = 1)."""
    tex = 40 * math.log(2)
    print(f"explicit time tau = {tex:.4f}")
    for z in (0.1, 0.2, 0.3):
        w, s = cell_sector(z, 0)
        row = [f"n=1: {d11_constants(w, s, np.ones(len(w)), (tex,))[tex][0] / z:.4f}"]
        for n in (2, 3, 4, 8):
            e, sl, m = bouquet_levels(z, n)
            row.append(f"n={n}: {d11_constants(e, sl, m, (tex,))[tex][0] / z:.4f}")
        print(f"   z={z}: kappa = c_min/z, separate cells:", ", ".join(row))
    zs = np.round(np.arange(0.01, 2.0001, 0.01), 2); cs, gs = [], []
    for z in zs:
        w, s = cell_sector(z, 0)
        cs.append(d11_constants(w, s, np.ones(len(w)), (tex,))[tex][0]); gs.append(w[1] - w[0])
    cs, gs = np.array(cs), np.array(gs)
    A = np.trapz(np.concatenate([[0], cs]), np.concatenate([[0], zs]))
    print(f"   one plaquette, fine grid: max c_min {cs.max():.4f} at z = {zs[cs.argmax()]:.2f}; A(inf) = {A:.4f}; "
          f"lowest gap minimum {gs.min():.5f} at z = {zs[gs.argmin()]:.2f} (log(2/min) = {math.log(2 / gs.min()):.4f})")
    zst = 2 * 12 ** -0.25; w, s = cell_sector(zst, 0, nlev=2)
    print(f"   (D.44) check: radial gap at u* (z = 2u* = {zst:.5f}) = {w[1] - w[0]:.6f} < 133/(48 sqrt 3) = {133 / (48 * 3 ** 0.5):.6f}")

if __name__ == "__main__":
    {"stage1": stage1, "stage2": stage2, "stage2b": stage2b, "explicit": explicit}[sys.argv[1]]()
