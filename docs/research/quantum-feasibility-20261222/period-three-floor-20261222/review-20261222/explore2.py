"""UNREGISTERED exploratory check of the one-site extension lemma (review only).
Open chains whose ONLY generic window (x_i != x_(i+2)) sits at one end, and a ring
whose only generic windows are adjacent to one site."""
import sys; sys.path.insert(0, '.')
from indep import open_terms, kernel_dim, zsum_vecs, const_vec, ring_kernels, log

def open_row(x):
    N = len(x) + 1; terms = open_terms(list(x)); row = []
    gen = [i for i in range(len(x) - 2) if x[i] != x[i + 2]]
    for k in range(N + 1):
        d, ranks, mx, cert = kernel_dim(N, k, terms, known_null=(zsum_vecs(list(x)) if 0 < k < N else const_vec))
        row.append(f"{mx}" + ("" if cert == mx else f"(cert{cert})"))
    log(f"open x={x} generic windows at {gen}: nullity k=0..{N}:", " ".join(row))

open_row((1, 2, 1, 2, 1, 2, 3))        # only the last window generic
open_row((3, 1, 2, 1, 2, 1, 2))        # only the first window generic
open_row((1, 1, 1, 1, 1, 2))           # uniform except the last increment
open_row((1, 2, 1, 2, 1, 2, 1))        # fully 2-periodic: control, expect one multiplet per S
ring_kernels("x=(1,2,1,2,1,2,1,3)", (1, 2, 1, 2, 1, 2, 1, 3), [8])
