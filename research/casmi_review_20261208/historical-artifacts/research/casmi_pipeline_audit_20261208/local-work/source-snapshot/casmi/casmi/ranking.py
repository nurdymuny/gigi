"""Ranking contracts, independent of the pretrained spectrum encoder.

Identity follows the official CASMI metric (stereo removal before tautomer
canonicalization), pinned to its RDKit version. No candidate uses an answer.
"""
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=800000)
def canonical_identity(smiles):
    import rdkit
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    if rdkit.__version__ != '2026.03.3':
        raise RuntimeError('official metric requires RDKit 2026.03.3')
    RDLogger.DisableLog('rdApp.*')
    if not isinstance(smiles, str):
        return None
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    Chem.RemoveStereochemistry(mol)
    mol = rdMolStandardize.TautomerEnumerator().Canonicalize(mol)
    return Chem.MolToInchiKey(mol)[:14]


def require_excluded(queries, pretrained):
    if set(queries.values()) & set(pretrained.values()):
        raise ValueError('canonical molecule overlap with pretraining')


def pair_rows(groups, max_negatives=8):
    """Equal total squared-target weight per molecule with available pairs.

    Candidate order is frozen before this call; the first negatives are used,
    without mining on test predictions. Missing-target groups supply no fit
    rows but remain in the scoring denominator.
    """
    xs, ys, owners = [], [], []
    for g, (x, truth) in enumerate(groups):
        truth = np.asarray(truth, bool)
        positive = np.flatnonzero(truth)
        negative = np.flatnonzero(~truth)[:max_negatives]
        if not len(positive) or not len(negative):
            continue
        weight = 1. / np.sqrt(len(negative))
        xs.extend((x[positive[0]] - x[negative]) * weight)
        ys.extend([weight] * len(negative))
        owners.extend([g] * len(negative))
    if not xs:
        raise ValueError('no supervised candidate pairs')
    return np.array(xs), np.array(ys), np.array(owners)


def fit_scaler(training_rows):
    scale = np.linalg.norm(training_rows, axis=0)
    return np.where(scale > 1e-12, scale, 1.)


def independent_columns(training_rows):
    """Fixed-order span basis at 1e-12 relative SVD rank tolerance, train only.

    This removes redundant coordinates, not merely correlated ones. A retained
    near-collinear basis can still trigger the solver's 1e6 condition refusal.
    """
    norms = np.linalg.norm(training_rows, axis=0)
    selected = []
    for j in np.flatnonzero(norms > 1e-12):
        trial = selected + [int(j)]
        singular = np.linalg.svd(training_rows[:, trial] / norms[trial], compute_uv=False)
        rank = int(np.count_nonzero(singular > 1e-12 * singular[0]))
        if rank > len(selected):
            selected.append(int(j))
    return np.array(selected, dtype=int)


def expand_context(x, context):
    return np.column_stack([x] + [x * c for c in context])


def mass_candidates(sorted_masses, observed_neutral_masses, ppm=10.):
    ids = set()
    for m in observed_neutral_masses:
        if not np.isfinite(m) or m <= 0:
            continue
        lo, hi = np.searchsorted(sorted_masses, [m * (1 - ppm * 1e-6), m * (1 + ppm * 1e-6)])
        hi = np.searchsorted(sorted_masses, m * (1 + ppm * 1e-6), side='right')
        ids.update(range(int(lo), int(hi)))
    return np.array(sorted(ids), dtype=np.int64)


def stable_rank(scores, candidate_ids):
    scores = np.asarray(scores)
    if not np.isfinite(scores).all():
        raise ValueError('finite scores required')
    return sorted(range(len(scores)), key=lambda i: (-scores[i], candidate_ids[i]))
