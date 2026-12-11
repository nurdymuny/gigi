"""Static package verification and synthetic AN1 counterexamples; no cohort access.

Audit of ef9307ba, not a corrected experiment or a passing deployment gate.
The reaction fixture deliberately mocks chemistry to isolate cap/dedup logic.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

import numpy as np
import pandas as pd
from rdkit import Chem


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def audit(package, baseline, chemistry, r1_core):
    here = Path(__file__).resolve().parent
    build = json.loads((here / 'an1-notebook-build.json').read_text())
    nb_bytes = (package / 'casmi-b0-an1-analogs.ipynb').read_bytes()
    meta_bytes = (package / 'kernel-metadata.json').read_bytes()
    assert sha(nb_bytes) == build['notebook_sha256']
    assert sha(meta_bytes) == build['kernel_metadata_sha256']
    nb, meta = json.loads(nb_bytes), json.loads(meta_bytes)
    assert meta['is_private'] is True
    assert meta['enable_internet'] is False and meta['enable_gpu'] is True
    assert meta['dataset_sources'] == [
        'ahmedberatozer/casmi26-v2-pool', 'ahmedberatozer/casmi26-v3-models',
        'dmitriigluzdov/casmi26-fold-safe-fpnet', 'metric/rdkit-2026-3-3-wheel']
    for cell in nb['cells']:
        if cell['cell_type'] == 'code':
            compile(''.join(cell['source']), '<notebook cell>', 'exec')
    tree = ast.parse(''.join(nb['cells'][1]['source']))
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                      and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'FILES')
    assert ast.unparse(assignment.value.func) == 'json.loads'
    files = json.loads(ast.literal_eval(assignment.value.args[0]))
    for name, body in files.items():
        assert sha(body.encode()) == build['embedded_files'][name], name
    for name in build['b0_files_identical']:
        assert files[name].encode() == (baseline / name).read_bytes(), name
    assert len(json.loads(files['an1_np_fold_keys.json'])) == 265
    # Notebook sources are verified as data; only the numerical AN1 module is loaded.
    module = ModuleType('checked_an1')
    exec(compile(files['an1_kaggle.py'], '<verified AN1 module>', 'exec'), module.__dict__)
    chem = load_module('checked_chemistry', chemistry)
    r1 = load_module('checked_r1', r1_core)
    sys.path.insert(0, str(baseline))
    import inference_adapter as IA

    # Capture the actual inputs rank_group hands to its generator, before evidence/ranking.
    class Captured(Exception):
        pass

    captured = {}
    ch = module.Channel.__new__(module.Channel)
    ch.helpers = SimpleNamespace(
        chem=chem, frag=None,
        fpnet=SimpleNamespace(prep_peaks=lambda mz, intensity, precursor: (mz, intensity)),
        spectra=SimpleNamespace(merge_spectra=lambda rows: rows[0]))

    def capture(zq, measured, listed):
        captured.update(zq=zq.copy(), measured=measured.copy())
        raise Captured

    ch.generate = capture
    row = {'molecule_id': 'synthetic-query', 'precursor_mz': 101.00727645217,
           'adduct': '[M+H]+', 'ionization_mode': 'negative',
           'collision_energy_ev': [10.], 'ms2_mzs': [20.], 'ms2_normalized_intensities': [1.]}
    group = IA.prepare_views([row, dict(row, collision_energy_ev=[20.])], ch.helpers).groups[0]
    assert group.singles == 2 and group.merges == 1
    z = np.array([[10., 0.], [10., 0.], [0., 10.]])
    try:
        ch.rank_group(group, z, np.zeros_like(z), [], [])
    except Captured:
        pass
    np.testing.assert_array_equal(captured['zq'], z[0])
    assert not np.array_equal(captured['zq'], z[2])
    r1_masses, skipped = r1.neutral_masses(group.rows, chem.ADDUCTS)
    assert len(captured['measured']) == 2 and len(r1_masses) == 0
    assert skipped == {'polarity_mismatch': 2}

    # Actual generate() control flow, 51 distinct products and the production cap of 50.
    # Mock reaction/mass helpers: this proves ordering semantics, not chemical reachability.
    ch = module.Channel.__new__(module.Channel)
    ch.lib = np.array([0])
    ch.lib_mass = np.array([100. - module.MASS['O']])
    ch.fp = np.array([[128]], dtype=np.uint8)
    ch.nbits = 1
    ch.pool = pd.DataFrame({'smiles': ['C']})
    ch.helpers = SimpleNamespace(
        chem=SimpleNamespace(standardize_smiles=lambda s: s, mol_props=lambda s: ('fixture', 100.)),
        canonicalize=lambda s: s)

    class Reaction:
        def RunReactants(self, reactants):
            return [(Chem.MolFromSmiles('C' * n),) for n in range(1, 52)]

    saved_ops = module.OPS
    module.OPS = {'hydroxylation': saved_ops['hydroxylation']}
    ch.rx = {'hydroxylation': [Reaction()]}
    try:
        truth_removed = ch.generate(np.array([1.]), [100.], [])
        evaluation_present = [p for p in truth_removed if p['identity'] != 'C']
        deployed_present = ch.generate(np.array([1.]), [100.], ['C'])
    finally:
        module.OPS = saved_ops
    assert len(truth_removed) == 50
    assert len(evaluation_present) == 49 and len(deployed_present) == 50
    assert [p['identity'] for p in deployed_present[:-1]] == [p['identity'] for p in evaluation_present]
    assert deployed_present[-1]['identity'] == 'C' * 51

    return {
        'kind': 'an1_static_and_synthetic_preflight', 'reviewed_commit': 'ef9307ba',
        'notebook_sha256': sha(nb_bytes), 'metadata_sha256': sha(meta_bytes),
        'embedded_module_sha256': sha(files['an1_kaggle.py'].encode()),
        'r1_core_sha256': sha(r1_core.read_bytes()), 'chemistry_sha256': sha(chemistry.read_bytes()),
        'package_integrity_pass': True, 'b0_files_byte_identical': len(build['b0_files_identical']),
        'private_notebook': True, 'internet_off': True,
        'synthetic_findings': {
            'parent_views': {'actual': captured['zq'].tolist(), 'r1_merged': z[2].tolist(),
                             'matches_r1': False},
            'contradictory_polarity': {'an1_accepted_masses': len(captured['measured']),
                                     'r1_accepted_masses': len(r1_masses), 'r1_skipped': skipped},
            'truth_present_cap': {'evaluation_products': len(evaluation_present),
                                 'notebook_products': len(deployed_present), 'lists_identical': False}},
        'ready_for_registered_probe': False,
        'cohort_or_holdout_opened': False, 'fitting_or_inference': False,
        'kaggle_upload_or_submission': False,
        'scope': 'Counterexamples establish semantic differences, not their cohort MRR impact.'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    for flag in ('package', 'baseline', 'chemistry', 'r1-core', 'out'):
        ap.add_argument('--' + flag, type=Path, required=True)
    args = ap.parse_args()
    result = audit(args.package, args.baseline, args.chemistry, args.r1_core)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
