"""Tier A candidate rule (REGISTRATION-TIER-A-CANDIDATES.md, Amendment 1): a drop-in replacement for B0's
`mass_candidates`, shared by the Mac build, the Windows B0 runs and the Kaggle notebook.

Base candidates (pool src 1-3) inside the inclusive 10-ppm union are kept exactly as deployed. New-source candidates
(src >= 4) in the same window are kept only up to `cap`, the smallest |ppm| error first (min over the finite
observed neutral masses; ties by pid). The result is returned in pid (mass) order, as the deployed function does.
With no src >= 4 rows it equals the deployed rule exactly (control C2).
"""
import numpy as np

CAP = 150
PPM = 10.


def make_rule(src, cap=CAP, ppm=PPM):
    src = np.asarray(src)

    def mass_candidates(sorted_masses, observed_neutral_masses):
        ids, obs = set(), []
        for mass in observed_neutral_masses:
            if not np.isfinite(mass) or mass <= 0:
                continue
            obs.append(float(mass))
            low = np.searchsorted(sorted_masses, mass * (1 - ppm * 1e-6))
            high = np.searchsorted(sorted_masses, mass * (1 + ppm * 1e-6), side="right")
            ids.update(range(int(low), int(high)))
        ids = np.array(sorted(ids), dtype=np.int64)
        if not len(ids):
            return ids
        new = ids[src[ids] >= 4]
        if len(new) > cap:
            m = np.asarray(sorted_masses, float)[new]
            o = np.asarray(obs)
            err = np.min(np.abs(m[:, None] - o[None, :]) / o[None, :] * 1e6, axis=1)
            new = new[np.lexsort((new, err))[:cap]]
        return np.sort(np.r_[ids[src[ids] <= 3], new]).astype(np.int64)

    return mass_candidates
