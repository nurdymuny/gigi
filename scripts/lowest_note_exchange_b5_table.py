"""Theorem B.5 inputs (66-page revision): the j=2, m=0 bottom-branch quantities R_i, q_i^*, T_i, from the validated
block operators of the tower code, against the closed forms in the table.  Spatial parts only (left copies and the
colour trace factored out, as in the table)."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lowest_note_berger_tower import operators
for t in (1.5, 3.0, 4.5):
    b = np.sqrt(t + 8) - np.sqrt(t); h2 = 4 / (8 + b * b); h = np.sqrt(h2); l = -b * h / 2
    out = []
    for i in (0, 1):
        L, G0, W, Gp, k, ci = operators(1.0, t, i)
        lam, V = np.linalg.eigh(L); ia = np.argmin(abs(lam - b)); a = V[:, ia]
        R = np.linalg.norm(W @ a) ** 2
        D = G0.conj().T @ G0; gq = Gp.conj().T @ a; q = np.real(gq.conj() @ np.linalg.solve(D, gq))
        phys = [d for d in range(len(lam)) if abs(lam[d]) > 1e-9 and d != ia]
        T = sum(abs((lam[ia] + lam[d] - ci) * (V[:, d].conj() @ W @ a)) ** 2 for d in phys)
        out.append((R, q, T))
    pred = [(2 * h2, l * l / 8, 0.0),
            (1 - h2, h2 / (4 * (1 + 1 / t)), (b - 2 * np.sqrt(t) - 4 / np.sqrt(t)) ** 2 * (l + np.sqrt(t) * h) ** 2 / (1 + t))]
    for i in (0, 1):
        print(f"t={t} i={i + 1}: R {out[i][0]:.10f} vs {pred[i][0]:.10f} | q* {out[i][1]:.10f} vs {pred[i][1]:.10f} | T {out[i][2]:.10f} vs {pred[i][2]:.10f}")
