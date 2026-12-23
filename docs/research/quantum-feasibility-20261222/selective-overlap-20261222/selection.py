"""Remove only overlap families implied through larger common marginals."""
from collections import defaultdict
from unittest.mock import patch

import rdm_dual
from rdm_maps import overlaps, observables, windows


def select(win):
    full = overlaps(win)
    by = defaultdict(list)
    for a, b, L in full:
        by[L].append((a, b, L))
    kept = []
    for L in sorted(by, key=lambda L: (-len(L), L)):
        containing = [i for i, w in enumerate(win) if set(L) <= set(w)]
        parent = {i: i for i in containing}

        def root(i):
            while parent[i] != i:
                i = parent[i]
            return i

        def join(a, b):
            a, b = root(a), root(b)
            if a == b:
                return False
            parent[b] = a
            return True

        for a, b, K in kept:
            if set(L) <= set(K):
                join(a, b)
        for edge in by[L]:
            if join(*edge[:2]):
                kept.append(edge)
    return [e for e in full if e in kept]


def plan(n):
    win = windows(n)
    full = overlaps(win)
    kept = select(win)
    number = lambda edges: sum(len(observables(len(L))) for _, _, L in edges)
    return dict(full=full, kept=kept, full_equalities=number(full),
                kept_equalities=number(kept))


def compressed(case, cuts, spin, kept):
    # The old layout has one module-local overlap iterator. Substitute its
    # exact subset for this one serial solve; no old source or cone changed.
    win = windows(case["n"])

    def selected(actual):
        assert actual == win
        return kept

    with patch.object(rdm_dual, "overlaps", selected):
        record = rdm_dual.solve(case, cuts, spin, True)
    assert record["overlap_equalities"] == sum(len(observables(len(L))) for _, _, L in kept)
    return record
