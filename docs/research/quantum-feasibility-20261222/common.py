"""Local statevector and independent classical spin-matrix primitives."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np
import scipy.linalg as la

HERE = Path(__file__).resolve().parent
I = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
BOND = np.kron(X, X) + np.kron(Y, Y) + np.kron(Z, Z)


def save(name, value):
    path = HERE / name
    if path.exists():
        raise FileExistsError(f"refusing to replace {path.name}")
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def h_bit(n, edges, states):
    """Integer H in the stated computational basis; no circuit evolution."""
    lookup = {int(b): i for i, b in enumerate(states)}
    h = np.zeros((len(states), len(states)), dtype=np.int64)
    for i, b in enumerate(states):
        for p, q, j in edges:
            different = (int(b) >> p ^ int(b) >> q) & 1
            h[i, i] += j * (1 - 2 * different)
            if different:
                new = int(b) ^ (1 << p) ^ (1 << q)
                h[lookup[new], i] += 2 * j
    return h


def h_kron(n, edges):
    h = np.zeros((1 << n, 1 << n), dtype=complex)
    for i, j, coefficient in edges:
        for pauli in (X, Y, Z):
            factor = np.array([[1]], dtype=complex)
            for p in reversed(range(n)):
                factor = np.kron(factor, pauli if p in (i, j) else I)
            h += coefficient * factor
    return h


def bond_gate(state, p, q, time):
    """Act with exp(-it(XX+YY+ZZ))=exp(it)(cos(2t)I-i sin(2t)SWAP)."""
    index = np.arange(len(state), dtype=np.int64)
    mask = ((index >> p) ^ (index >> q)) & 1
    swapped = index ^ (mask << p) ^ (mask << q)
    return np.exp(1j * time) * (np.cos(2 * time) * state - 1j * np.sin(2 * time) * state[swapped])


def step(state, edges, total, reps=5):
    """Symmetric second-order product of exact local bond gates."""
    for _ in range(reps):
        for p, q, j in edges:
            state = bond_gate(state, p, q, j * total / (2 * reps))
        for p, q, j in reversed(edges):
            state = bond_gate(state, p, q, j * total / (2 * reps))
    return state


def basis(n, b):
    v = np.zeros(1 << n, complex)
    v[b] = 1
    return v


def gevp(h, s, cutoff, relative=False):
    eig, vec = la.eigh((s + s.conj().T) / 2)
    keep = eig > cutoff * (eig[-1] if relative else 1)
    assert np.any(keep)
    orth = vec[:, keep] / np.sqrt(eig[keep])
    a = orth.conj().T @ h @ orth
    w, v = la.eigh((a + a.conj().T) / 2)
    return float(w[0]), orth @ v[:, 0], int(keep.sum()), eig


def kqd(vectors, h, ladder=(1, 2, 4, 6, 8, 10)):
    out = []
    for r in ladder:
        w = vectors[:, :r]
        s = w.conj().T @ w
        a = w.conj().T @ h @ w
        value, c, rank, eig = gevp(a, s, 1e-10, relative=True)
        state = w @ c
        state /= la.norm(state)
        energy = float(np.vdot(state, h @ state).real)
        residual = float(la.norm(h @ state - energy * state))
        out.append(dict(r=r, rank=rank, gevp=value, energy=energy,
                        residual=residual, gram_min=float(eig[0]),
                        direct_difference=abs(value-energy)))
    return out


def pairings(indices):
    if not indices:
        yield ()
        return
    i = indices[0]
    for j in indices[1:]:
        rest = tuple(x for x in indices[1:] if x != j)
        for tail in pairings(rest):
            yield ((i, j),) + tail


def fstr(x):
    return str(x)
