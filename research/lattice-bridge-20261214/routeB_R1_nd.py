"""Route B, R1: a geometric nested-dissection ordering for the bordered slice system, so that the direct shift-invert
solve of R1 fits in memory on V2w. Unknowns are placed at points of R^4 (link components at the link's midpoint, site
components at the vertex); the set is split at the median of its widest coordinate, the unknowns of one side that touch
the other side form the separator, and the ordering is (left, right, separator), recursively.
"""
import numpy as np
import scipy.sparse as sp


def nd_order(pattern, X, leaf=96):
    """pattern: symmetric sparse matrix (n x n); X: (n, d) positions. Returns a permutation (array of indices)."""
    A = (abs(pattern) + abs(pattern).T).tocsr()
    A.data[:] = 1.0
    n = A.shape[0]
    out = []
    stack = [(np.arange(n), 0)]
    # iterative post-order: a node is (indices, state); state 0 = split, state 1 = emit separator
    work = [("split", np.arange(n))]
    while work:
        kind, idx = work.pop()
        if kind == "emit":
            out.append(idx)
            continue
        if len(idx) <= leaf:
            out.append(idx)
            continue
        Y = X[idx]
        ax = int(np.argmax(Y.max(0) - Y.min(0)))
        order = np.argsort(Y[:, ax], kind="stable")
        half = len(idx) // 2
        left, right = idx[order[:half]], idx[order[half:]]
        # separator: left unknowns with a neighbour in right
        sub = A[left][:, right]
        touch = np.diff(sub.indptr) > 0
        sep = left[touch]
        left_in = left[~touch]
        # emit order: left_in (recursive), right (recursive), then sep; the stack is LIFO
        work.append(("emit", sep))
        work.append(("split", right))
        work.append(("split", left_in))
    perm = np.concatenate(out) if out else np.arange(n)
    assert len(perm) == n and len(np.unique(perm)) == n
    return perm


def positions(C, nlink_comp=3, nsite_comp=3):
    E = np.array(C.edges)
    mid = 0.5 * (C.P[E[:, 0]] + C.P[E[:, 1]])
    return np.vstack([np.repeat(mid, nlink_comp, axis=0), np.repeat(C.P, nsite_comp, axis=0)])
