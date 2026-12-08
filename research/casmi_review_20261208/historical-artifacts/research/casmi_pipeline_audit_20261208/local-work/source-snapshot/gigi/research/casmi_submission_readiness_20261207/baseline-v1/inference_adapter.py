"""Label-free FPNet views and the frozen eight-evidence baseline representation.

Algebra/preprocessing provenance: voracity-casmi26 scripts/build_rank_features.py,
scripts/candidate_features.py, scripts/build_bit_development.py, casmi/ranking.py.
This module does not import those research loaders, fit a model, read query
identities, select a checkpoint, open a dataset or choose a path on import.
Upstream helpers/assets must be separately pinned and verified by the runner.
No new license grant or change to upstream terms is implied.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import hashlib
from pathlib import Path

import numpy as np


BASE_NAMES = ("fp_mean", "fp_max", "fp_min", "fp_merged", "soft_tanimoto",
              "element_agreement", "precursor_agreement", "fragment_coverage")
MEASURED_COLUMNS = ("molecule_id", "precursor_mz", "adduct", "ionization_mode",
                    "collision_energy_ev", "ms2_mzs", "ms2_normalized_intensities")


@lru_cache(maxsize=800000)
def canonical_identity(smiles):
    """Official metric identity; candidate structures only, never query labels."""
    import rdkit
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    if rdkit.__version__ != "2026.03.3":
        raise RuntimeError("official metric requires RDKit 2026.03.3")
    RDLogger.DisableLog("rdApp.*")
    if not isinstance(smiles, str):
        return None
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    Chem.RemoveStereochemistry(mol)
    mol = rdMolStandardize.TautomerEnumerator().Canonicalize(mol)
    return Chem.MolToInchiKey(mol)[:14]


@dataclass
class Helpers:
    chem: object
    fpnet: object
    spectra: object
    frag: object
    canonicalize: object = canonical_identity


@dataclass
class CandidateAssets:
    pool: object
    packed_fingerprints: object
    fragment_masses: object
    fragment_offsets: object
    nbits: int

    def __post_init__(self):
        if not {"smiles", "mass", "formula"} <= set(self.pool.columns):
            raise ValueError("candidate pool needs smiles, mass and formula columns")
        self.packed_fingerprints = np.asarray(self.packed_fingerprints)
        self.fragment_masses = np.asarray(self.fragment_masses)
        self.fragment_offsets = np.asarray(self.fragment_offsets)
        masses = self.pool.mass.to_numpy(float)
        if not np.isfinite(masses).all() or not np.all(np.diff(masses) >= 0):
            raise ValueError("candidate masses must be finite and sorted")
        if self.packed_fingerprints.ndim != 2 or self.packed_fingerprints.shape[0] != len(self.pool):
            raise ValueError("candidate fingerprint row alignment")
        if self.packed_fingerprints.dtype != np.uint8:
            raise ValueError("candidate fingerprints must be packed uint8")
        if not isinstance(self.nbits, int) or not 0 < self.nbits <= self.packed_fingerprints.shape[1] * 8:
            raise ValueError("candidate fingerprint bit width mismatch")
        offsets = self.fragment_offsets
        if (offsets.shape != (len(self.pool) + 1,) or not np.issubdtype(offsets.dtype, np.integer)
                or offsets[0] != 0 or np.any(np.diff(offsets) < 0)
                or offsets[-1] != len(self.fragment_masses)):
            raise ValueError("candidate fragment offsets do not align")
        if self.fragment_masses.ndim != 1 or not np.isfinite(self.fragment_masses).all():
            raise ValueError("candidate fragment masses must be finite")


@dataclass(frozen=True)
class GroupViews:
    molecule_id: str
    rows: tuple
    start: int
    singles: int
    merges: int


@dataclass(frozen=True)
class ViewPlan:
    groups: tuple
    items: tuple


@dataclass(frozen=True)
class GroupEvidence:
    molecule_id: str
    pids: np.ndarray
    identities: tuple
    raw_base8: np.ndarray
    base8: np.ndarray
    context32: np.ndarray
    baseline: np.ndarray
    context: np.ndarray


class NoCandidatesError(ValueError):
    """An explicit no-answer, never a fabricated sample-submission fallback."""

    def __init__(self, molecule_id):
        self.molecule_id = molecule_id
        super().__init__(f"no valid candidates within the frozen 10 ppm window for molecule_id {molecule_id!r}")


def energy_values(row):
    value = row["collision_energy_ev"]
    values = np.asarray([] if value is None else value, float).reshape(-1)
    return values[np.isfinite(values)]


def _model_item(row, helpers, mz=None, intensity=None, energy=None, n_merged=None):
    mz = row["ms2_mzs"] if mz is None else mz
    intensity = row["ms2_normalized_intensities"] if intensity is None else intensity
    energies = energy_values(row)
    ce = (float(energies.mean()) if len(energies) else np.nan) if energy is None else energy
    pm, pi = helpers.fpnet.prep_peaks(mz, intensity, row["precursor_mz"])
    return dict(mz=pm, it=pi, prec=float(row["precursor_mz"]), adduct_ix=helpers.chem.adduct_index(row["adduct"]),
                ce=ce if np.isfinite(ce) else 0., ce_known=float(np.isfinite(ce)),
                n_merged=min(max(1, len(energies)) if n_merged is None else n_merged, 8),
                mode=1. if str(row["ionization_mode"]).lower() in ["positive", "pos", "1"] else -1.)


def prepare_views(records, helpers):
    """Group opaque IDs; retain first eight rows per mode in canonical source order.

Only measured columns and an optional stable source row_id are accepted. If
row_id is absent on every row, the caller's input order defines it. A caller
doing a development replay must pass only these columns, with answers removed.
"""
    if hasattr(records, "to_dict"):
        records = records.to_dict("records")
    records = [dict(record) for record in records]
    if not records:
        raise ValueError("at least one measured spectrum is required")
    presence = ["row_id" in record for record in records]
    if any(presence) and not all(presence):
        raise ValueError("row_id must be present on every row or absent on every row")
    grouped, row_ids = {}, set()
    for index, record in enumerate(records):
        columns = set(record)
        if not set(MEASURED_COLUMNS) <= columns or columns - set(MEASURED_COLUMNS) - {"row_id"}:
            raise ValueError("input column boundary: only measured columns and optional row_id are allowed")
        mid = record["molecule_id"]
        if not isinstance(mid, str) or not mid:
            raise ValueError("molecule_id must be a nonempty opaque string")
        source_id = record.get("row_id", index)
        if not isinstance(source_id, (int, np.integer)) or isinstance(source_id, bool) or source_id < 0 or source_id in row_ids:
            raise ValueError("row_id must be a globally unique nonnegative integer")
        row_ids.add(source_id)
        record["row_id"] = int(source_id)
        mz, intensity = np.asarray(record["ms2_mzs"], float), np.asarray(record["ms2_normalized_intensities"], float)
        if (mz.ndim != 1 or intensity.shape != mz.shape or not np.isfinite(mz).all()
                or not np.isfinite(intensity).all() or np.any(intensity < 0)):
            raise ValueError("peak arrays must be aligned finite vectors with nonnegative intensity")
        if not np.isfinite(record["precursor_mz"]) or record["precursor_mz"] <= 0:
            raise ValueError("precursor_mz must be finite and positive")
        if not isinstance(record["ionization_mode"], str) or not isinstance(record["adduct"], str):
            raise ValueError("ionization_mode and adduct must be strings")
        grouped.setdefault(mid, []).append(record)
    groups, items = [], []
    for mid in sorted(grouped):
        selected, counts = [], {}
        for record in sorted(grouped[mid], key=lambda value: value["row_id"]):
            mode = record["ionization_mode"]
            if counts.get(mode, 0) < 8:
                selected.append(record)
                counts[mode] = counts.get(mode, 0) + 1
        singles = [_model_item(record, helpers) for record in selected]
        merges = []
        for mode in sorted({record["ionization_mode"] for record in selected}):
            rows = [record for record in selected if record["ionization_mode"] == mode]
            mz, intensity = helpers.spectra.merge_spectra([(r["ms2_mzs"], r["ms2_normalized_intensities"]) for r in rows])
            energies = [value for record in rows for value in energy_values(record)]
            merges.append(_model_item(rows[0], helpers, mz, intensity,
                                      float(np.mean(energies)) if energies else np.nan,
                                      sum(max(1, len(energy_values(record))) for record in rows)))
        groups.append(GroupViews(mid, tuple(selected), len(items), len(singles), len(merges)))
        items.extend(singles + merges)
    return ViewPlan(tuple(groups), tuple(items))


def build_evidence(group, logits, element_logits, assets, helpers):
    """Exact candidate algebra on global cached or freshly inferred view outputs."""
    z, e = np.asarray(logits), np.asarray(element_logits)
    stop = group.start + group.singles + group.merges
    if (z.ndim != 2 or e.ndim != 2 or z.shape[1] != assets.nbits or e.shape != (len(z), 10)
            or group.start < 0 or stop > len(z) or group.singles < 1 or group.merges < 1
            or len(group.rows) != group.singles):
        raise ValueError("encoder outputs do not align with the declared view plan")
    if not np.isfinite(z[group.start:stop]).all() or not np.isfinite(e[group.start:stop]).all():
        raise ValueError("encoder outputs must be finite")
    rows = group.rows
    observed = np.asarray(helpers.chem.neutral_mass([r["precursor_mz"] for r in rows], [r["adduct"] for r in rows]), float)
    if observed.shape != (len(rows),):
        raise ValueError("neutral masses do not align with measured rows")
    mass = assets.pool.mass.to_numpy(float)
    pids = mass_candidates(mass, observed)
    kept, identities, seen = [], [], set()
    for pid in pids:
        identity = helpers.canonicalize(assets.pool.iloc[pid].smiles)
        if identity and identity not in seen:
            seen.add(identity)
            kept.append(int(pid))
            identities.append(identity)
    pids = np.array(kept, dtype=int)
    if not len(pids):
        raise NoCandidatesError(group.molecule_id)
    base = np.zeros((len(pids), 8), float)
    fps = np.unpackbits(assets.packed_fingerprints[pids], axis=1)[:, :assets.nbits].astype(np.float64)
    zz = z[group.start:group.start + group.singles].astype(float)
    ze = e[group.start:group.start + group.singles].astype(float)
    zm = z[group.start + group.singles:stop].astype(float)
    dot = fps @ zz.T
    base[:, 0] = dot.mean(axis=1)
    base[:, 1] = dot.max(axis=1)
    base[:, 2] = dot.min(axis=1)
    base[:, 3] = (fps @ zm.T).mean(axis=1)
    prob = 1. / (1. + np.exp(-np.clip(zz.mean(axis=0), -60, 60)))
    intersection = fps @ prob
    base[:, 4] = intersection / np.maximum(1e-12, fps.sum(axis=1) + prob.sum() - intersection)
    peaks = []
    for record in rows:
        pm, pi = helpers.fpnet.prep_peaks(record["ms2_mzs"], record["ms2_normalized_intensities"], record["precursor_mz"])
        peaks.append((pm, pi * pi, record["adduct"]))
    for j, pid in enumerate(pids):
        formula = helpers.chem.parse_formula(assets.pool.iloc[pid].formula) or {}
        counts = np.log1p([formula.get(atom, 0) for atom in ["C", "H", "N", "O", "P", "S", "F", "Cl", "Br", "I"]])
        base[j, 5] = -np.abs(ze - counts).mean()
        finite = observed[np.isfinite(observed) & (observed > 0)]
        base[j, 6] = -float(np.min(np.abs((mass[pid] - finite) / finite * 1e6)))
        fragments = assets.fragment_masses[assets.fragment_offsets[pid]:assets.fragment_offsets[pid + 1]]
        base[j, 7] = float(helpers.frag.frag_features(fragments, peaks)[1])
    raw = base.copy()
    sd = base.std(axis=0)
    base = (base - base.mean(axis=0)) / np.where(sd > 1e-12, sd, 1.)
    energies = [float(value) for record in rows for value in energy_values(record)]
    positive = float(np.mean([str(r["ionization_mode"]).lower() in ["positive", "pos", "1"] for r in rows]))
    context = np.array([positive, float(bool(energies) and np.mean(energies) >= 30.), float(len(rows) > 1)])
    expanded = np.column_stack([base] + [base * value for value in context])
    # The ranking-development baseline is intentionally NOT mean-centered.
    spread = float(np.std(raw[:, 3]))
    spread = spread if spread > 1e-12 else 1.
    baseline = raw[:, 3] / spread
    if not np.isfinite(expanded).all() or not np.isfinite(baseline).all():
        raise ValueError("candidate features must be finite")
    return GroupEvidence(group.molecule_id, pids, tuple(identities), raw, base, expanded, baseline, context)


def mass_candidates(sorted_masses, observed_neutral_masses):
    """Frozen inclusive 10 ppm union over measured neutral-mass estimates."""
    ids = set()
    for mass in observed_neutral_masses:
        if not np.isfinite(mass) or mass <= 0:
            continue
        low = np.searchsorted(sorted_masses, mass * (1 - 10. * 1e-6))
        high = np.searchsorted(sorted_masses, mass * (1 + 10. * 1e-6), side="right")
        ids.update(range(int(low), int(high)))
    return np.array(sorted(ids), dtype=np.int64)


class FPNetEncoder:
    """Pinned checkpoint inference only; no training or automatic asset download."""

    def __init__(self, checkpoint_path, expected_sha256, helpers, device="cpu", batch_size=16, threads=4):
        import torch
        if device not in ("cpu", "cuda"):
            raise ValueError("encoder device must be explicitly cpu or cuda")
        if device == "cuda" and not torch.cuda.is_available():
            raise ValueError("CUDA was requested but is unavailable")
        if not isinstance(batch_size, int) or batch_size < 1 or not isinstance(threads, int) or threads < 1:
            raise ValueError("positive encoder batch size and thread count required")
        with Path(checkpoint_path).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if not isinstance(expected_sha256, str) or len(expected_sha256) != 64 or actual != expected_sha256:
            raise ValueError("encoder checkpoint SHA-256 mismatch")
        torch.set_num_threads(threads)
        torch.manual_seed(628431)
        checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
        model = helpers.fpnet.FPNet(checkpoint["nbits"], d=checkpoint["d"], layers=checkpoint["layers"], heads=checkpoint.get("heads", 8))
        model.load_state_dict(checkpoint["model"], strict=True)
        self.model = model.to(device).eval()
        self.nbits = int(checkpoint["nbits"])
        self.helpers, self.device, self.batch_size = helpers, device, batch_size
        self.dtype = helpers.fpnet.autocast_dtype(device)

    def infer(self, items):
        import torch
        if not len(items):
            raise ValueError("encoder requires at least one prepared view")
        zs, es = [], []
        with torch.inference_mode():
            for start in range(0, len(items), self.batch_size):
                with torch.autocast("cuda", dtype=self.dtype, enabled=self.device == "cuda"):
                    z, e = self.model(*self.helpers.fpnet.collate(items[start:start + self.batch_size], self.device))
                zs.append(z.float().cpu().numpy())
                es.append(e.float().cpu().numpy())
        z, e = np.concatenate(zs), np.concatenate(es)
        if z.shape != (len(items), self.nbits) or e.shape != (len(items), 10) or not np.isfinite(z).all() or not np.isfinite(e).all():
            raise ValueError("encoder produced nonfinite or misaligned outputs")
        return z, e
