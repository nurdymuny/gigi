"""Portable inference for the five saved B0 outer-fold heads. No fitting or I/O of data.

Input base8 is already standardized within each query by the original evidence
builder. The separate offset is raw fp_merged / its candidate standard deviation,
without centering. This scorer must not normalize either input a second time.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import sparse

FEATURE_NAMES = ('fp_mean', 'fp_max', 'fp_min', 'fp_merged', 'soft_tanimoto',
                 'element_agreement', 'precursor_agreement', 'fragment_coverage')


def sha256(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def _parameters(head):
    coefficient = np.asarray(head['coefficients'], dtype=np.float64)
    scale = np.asarray(head['scale'], dtype=np.float64)
    beta = float(head['beta'])
    if coefficient.shape != (8,) or scale.shape != (8,):
        raise ValueError('head requires exactly eight coefficients and scales')
    if not np.isfinite(coefficient).all() or not np.isfinite(scale).all() or not np.isfinite(beta):
        raise ValueError('finite head parameters required')
    if np.any(scale <= 0):
        raise ValueError('positive training scale required')
    if not .01 <= beta <= 100.:
        raise ValueError('baseline beta must retain original calibration bounds')
    return coefficient, scale, beta


def validate_package(package):
    if package.get('schema') != 1 or package.get('kind') != 'frozen_b0_outer_fold_score_mean':
        raise ValueError('unsupported baseline package schema')
    if tuple(package.get('feature_names', ())) != FEATURE_NAMES:
        raise ValueError('baseline feature order differs from frozen B0')
    heads = package.get('heads', ())
    if len(heads) != 5 or [item.get('fold') for item in heads] != list(range(5)):
        raise ValueError('exactly five saved heads in fold order required')
    if package.get('ensemble') != dict(rule='arithmetic_mean_of_scores', fold_order=list(range(5))):
        raise ValueError('unchanged arithmetic mean ensemble required')
    for item in heads:
        _parameters(item)
    return package


def load_package(path, expected_sha256):
    if sha256(path) != expected_sha256:
        raise ValueError('baseline package hash mismatch')
    return validate_package(json.loads(Path(path).read_text(encoding='utf-8')))


def score_head(head, base8, baseline):
    coefficient, scale, beta = _parameters(head)
    matrix = sparse.csr_matrix(base8, dtype=np.float64, copy=True)
    if matrix.ndim != 2 or matrix.shape[1] != 8:
        raise ValueError('baseline requires exactly eight evidence columns')
    if not matrix.shape[0]:
        raise ValueError('nonempty candidate set required')
    # Match the archived CSR operation and its feature accumulation order.
    matrix.sum_duplicates()
    matrix.sort_indices()
    matrix.eliminate_zeros()
    offset = np.asarray(baseline, dtype=np.float64)
    if offset.shape != (matrix.shape[0],):
        raise ValueError('candidate/offset alignment mismatch')
    if not np.isfinite(matrix.data).all() or not np.isfinite(offset).all():
        raise ValueError('finite measured evidence and offset required')
    result = beta * offset + matrix @ (coefficient / scale)
    if not np.isfinite(result).all():
        raise ValueError('finite candidate scores required')
    return result


def score_ensemble(package, base8, baseline):
    validate_package(package)
    scores = np.stack([score_head(item, base8, baseline) for item in package['heads']], axis=0)
    result = scores.mean(axis=0)
    if not np.isfinite(result).all():
        raise ValueError('finite ensemble scores required')
    return result


def stable_order(scores, identities):
    values = np.asarray(scores, dtype=np.float64)
    identities = list(identities)
    if values.shape != (len(identities),) or not len(identities):
        raise ValueError('nonempty aligned candidate scores required')
    if not np.isfinite(values).all():
        raise ValueError('finite candidate scores required')
    if any(not isinstance(key, str) or not key for key in identities) or len(set(identities)) != len(identities):
        raise ValueError('unique nonempty canonical identities required')
    return sorted(range(len(values)), key=lambda i: (-values[i], identities[i]))
