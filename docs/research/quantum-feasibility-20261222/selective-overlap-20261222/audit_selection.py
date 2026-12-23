"""Independent path proof and zero-padding into the original dual layout."""
from collections import deque
from copy import deepcopy

from audit_maps import matching_overlaps, observable_count, windows
from audit_rdm import audit


def edges(raw):
    return [(a, b, tuple(L)) for a, b, L in raw]


def path(chosen, target):
    a, b, L = target
    q = deque([(a, [])]); seen = {a}
    while q:
        i, route = q.popleft()
        if i == b:
            return route
        for e in chosen:
            u, v, K = e
            if not set(L).issubset(K) or i not in (u, v):
                continue
            j = v if i == u else u
            if j not in seen:
                seen.add(j); q.append((j, route + [e]))
    return None


def verify_plan(n, record):
    full = matching_overlaps(windows(n)); kept = edges(record["kept"])
    assert edges(record["full"]) == full
    assert len(set(kept)) == len(kept) and kept == [e for e in full if e in kept]
    assert record["full_equalities"] == sum(observable_count(len(L)) for _, _, L in full)
    assert record["kept_equalities"] == sum(observable_count(len(L)) for _, _, L in kept)
    omitted = [e for e in full if e not in kept]
    proofs = []
    for e in omitted:
        route = path(kept, e)
        assert route is not None
        proofs.append(dict(omitted=e, path=route))
    return proofs


def missing_control(record):
    full = edges(record["full"]); kept = edges(record["kept"])
    for removed in kept:
        reduced = [e for e in kept if e != removed]
        missing = next((e for e in full if path(reduced, e) is None), None)
        if missing is not None:
            return dict(removed=removed, failed_implication=missing)
    raise AssertionError("deleted-edge negative control did not fail")


def overlap_labels(groups):
    return [f"overlap:{a}:{b}:{','.join(map(str,L))}:{i}"
            for a, b, L in groups for i in range(observable_count(len(L)))]


def padded_audit(case, cuts, record, selected):
    if record["status"] != "certified":
        assert record["status"] == "refused" and record["lower"] is None
        return None, 0
    kept = edges(selected["kept"]); full = matching_overlaps(windows(case["n"]))
    active = overlap_labels(kept); complete = overlap_labels(full)
    labels = record["labels"]
    split = len(labels)-len(active)
    assert split >= 0 and labels[split:] == active and not any(x.startswith("overlap:") for x in labels[:split])
    assert record["overlap_equalities"] == len(active)
    assert len(labels) == len(record["dual"]) == record["variables"]
    coefficients = dict(zip(active, record["dual"][split:]))
    padded = deepcopy(record)
    padded.update(labels=labels[:split]+complete,
                  dual=record["dual"][:split]+[coefficients.get(k, 0) for k in complete],
                  variables=split+len(complete), overlap_equalities=len(complete))
    return audit(case, cuts, padded)
