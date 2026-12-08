"""Exact peak identity; no lossy binning or rounding."""
import hashlib
import numpy as np


def peak_digest(mz, intensity):
    mz, intensity = np.asarray(mz, '<f8'), np.asarray(intensity, '<f8')
    if mz.ndim != 1 or intensity.ndim != 1 or len(mz) != len(intensity) or not np.isfinite(mz).all() or not np.isfinite(intensity).all():
        raise ValueError('invalid measured peak arrays')
    order = np.lexsort((intensity, mz))
    return hashlib.sha256(mz[order].tobytes() + intensity[order].tobytes()).hexdigest()
