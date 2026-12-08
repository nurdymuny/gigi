"""Independent candidate-evidence calculations; identical formulas in serial and workers."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
from casmi.ranking import canonical_identity, mass_candidates, expand_context

STATE = None


def initialize():
    global STATE
    from scripts.build_rank_features import CACHE, POOL, load_upstream, energy_values
    chem, fpnet, spec, frag = load_upstream()
    pool = pd.read_parquet(POOL / 'pool_meta.parquet')
    mass = pool.mass.to_numpy(float)
    assert np.all(np.diff(mass) >= 0)
    packed = np.load(POOL / 'pool_fp.npy', mmap_mode='r')
    fragments = np.load(POOL / 'pool_frag_mass.npy', mmap_mode='r')
    frag_off = np.load(POOL / 'pool_frag_off.npy', mmap_mode='r')
    identities = pd.read_parquet(CACHE / 'baseline/official-train-identities.parquet')
    key_by_smiles = dict(zip(identities.smiles, identities.official_key))
    with np.load(CACHE / 'pilot-v1/fpnet-predictions.npz') as pred:
        z, e = pred['z'], pred['e']
    config = json.loads((CACHE / 'baseline/fold-safe/MODEL_INPUTS.json').read_text())
    model = SimpleNamespace(nbits=config['output_bits'])
    STATE = (chem, fpnet, frag, pool, mass, packed, fragments, frag_off, key_by_smiles, z, e, model, energy_values)


def calculate(task):
    index, mol, rows, role = task
    chem, fpnet, frag, pool, mass, packed, fragments, frag_off, key_by_smiles, z, e, model, energy_values = STATE
    molecules = [mol]
    grouped_rows = {mol['key']: rows}
    role_map = {mol['key']: role}
    records, key_cache = [], {}
    data = {}
    for i, mol in enumerate(molecules):
        key = mol['key']; rows = grouped_rows[key]
        observed = chem.neutral_mass([r['precursor_mz'] for r in rows], [r['adduct'] for r in rows])
        pids = mass_candidates(mass, observed)
        kept, keys, seen = [], [], set()
        for pid in pids:
            if int(pid) not in key_cache:
                smiles = pool.iloc[pid].smiles
                key_cache[int(pid)] = key_by_smiles[smiles] if smiles in key_by_smiles else canonical_identity(smiles)
            identity = key_cache[int(pid)]
            if identity and identity not in seen:
                seen.add(identity); kept.append(int(pid)); keys.append(identity)
        pids = np.array(kept, dtype=int)
        base = np.zeros((len(pids), 8), float)
        if len(pids) and mol['singles']:
            fps = np.unpackbits(packed[pids], axis=1)[:, :model.nbits].astype(np.float64)
            zz = z[mol['start']:mol['start'] + mol['singles']].astype(float)
            ze = e[mol['start']:mol['start'] + mol['singles']].astype(float)
            zm = z[mol['start'] + mol['singles']:mol['start'] + mol['singles'] + mol['merges']].astype(float)
            dot = fps @ zz.T
            base[:, 0] = dot.mean(axis=1); base[:, 1] = dot.max(axis=1); base[:, 2] = dot.min(axis=1)
            base[:, 3] = (fps @ zm.T).mean(axis=1)
            prob = 1. / (1. + np.exp(-np.clip(zz.mean(axis=0), -60, 60)))
            intersection = fps @ prob
            base[:, 4] = intersection / np.maximum(1e-12, fps.sum(axis=1) + prob.sum() - intersection)
            peaks = []
            for row in rows:
                pm, pi = fpnet.prep_peaks(row['ms2_mzs'], row['ms2_normalized_intensities'], row['precursor_mz'])
                peaks.append((pm, pi * pi, row['adduct']))
            for j, pid in enumerate(pids):
                formula = chem.parse_formula(pool.iloc[pid].formula) or {}
                counts = np.log1p([formula.get(a, 0) for a in ['C', 'H', 'N', 'O', 'P', 'S', 'F', 'Cl', 'Br', 'I']])
                base[j, 5] = -np.abs(ze - counts).mean()
                finite = observed[np.isfinite(observed) & (observed > 0)]
                base[j, 6] = -float(np.min(np.abs((mass[pid] - finite) / finite * 1e6)))
                base[j, 7] = float(frag.frag_features(fragments[frag_off[pid]:frag_off[pid + 1]], peaks)[1])
        rawbase = base.copy()
        if len(base):
            sd = base.std(axis=0)
            base = (base - base.mean(axis=0)) / np.where(sd > 1e-12, sd, 1.)
        energy = [float(v) for r in rows for v in energy_values(r)]
        positive = float(np.mean([str(r['ionization_mode']).lower() in ['positive', 'pos', '1'] for r in rows])) if rows else 0.
        context = [positive, float(bool(energy) and np.mean(energy) >= 30.), float(len(rows) > 1)]
        x = expand_context(base, context)
        if not np.isfinite(x).all():
            raise ValueError('nonfinite features')
        data[f'x_{i}'] = x; data[f'base_{i}'] = rawbase
        records.append(dict(key=key, role=role_map[key], candidates=keys, pids=pids.tolist(),
                            spectra=len(rows), unknown_energy=not bool(energy), unknown_adducts=int(np.isnan(observed).sum())))
        if (i + 1) % 50 == 0:
            print(f'candidate features: {i + 1}/{len(molecules)}', flush=True)
    return index, data['x_0'], data['base_0'], records[0]
