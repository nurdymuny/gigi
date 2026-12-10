"""200-descriptor replay and input-readiness census. No rankings or fitting.

Use only existing development descriptor records and measured Tier 0 metadata.
This does not rerun the Enveda density test or read its truth positions.
"""
import argparse
from collections import defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import rdkit
from rdkit import Chem
from rdkit.Contrib.NP_Score import npscorer

WINDOWS_SHA = 'ff44e9bd6beaa00ed83d222619919a6de0f81d57ad13fce57362de92a563ed6e'
MAC_SHA = 'fad19fda1fbf6688c54a15f8dd6ff4fb8d4c0139a3c11537e9b81d1d0332a56c'
MODEL_SHA = '34db5b02d762e05a0243e640aee24202a5303b7ec810ced7ff929a233e082ab6'
POOL_SHA = '82b8c40315611289b9a4004b3af18d6d3402b3cd5baa4ee5723da07b7e2f6bb0'
ROWS_SHA = '01a352f64dbfad1ae2d5bfe7e3c45b332cf2c82f41d23b1dcb43ca88c012874e'
B0_SHA = 'd1d6e651175988a29542f3ec8192c9f47c491a62136702acd0180e464616abca'


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--buoyancy-run', type=Path, required=True); p.add_argument('--pool', type=Path, required=True)
    p.add_argument('--tier0', type=Path, required=True); p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    require(not a.out.exists(), 'new output path required')
    source = Path(npscorer.__file__); raw = source.read_bytes(); lf = raw.replace(b'\r\n', b'\n')
    require(hashlib.sha256(raw).hexdigest() == WINDOWS_SHA, 'Windows source hash differs')
    require(hashlib.sha256(lf).hexdigest() == MAC_SHA, 'normalized source does not match Mac receipt')
    require(lf.replace(b'\n', b'\r\n') == raw, 'difference is not exclusively line endings')
    model = source.parent/'publicnp.model.gz'
    require(sha(model) == MODEL_SHA and sha(a.pool/'pool_meta.parquet') == POOL_SHA, 'model/pool hash differs')
    prior = json.loads((a.buoyancy_run/'results.json').read_text())
    descriptor = a.buoyancy_run/'descriptors.npz'
    require(sha(descriptor) == prior['evidence_sha256']['descriptors.npz'], 'cached descriptor hash differs')
    with np.load(descriptor, allow_pickle=False) as z:
        selected = np.random.default_rng(20261210).choice(len(z['pids']), size=200, replace=False)
        pids, cached, confidence = z['pids'][selected], z['np_score'][selected], z['confidence'][selected]
    pool = pd.read_parquet(a.pool/'pool_meta.parquet', columns=['smiles'])
    weights = npscorer.readNPModel(str(model))
    errors, conf_errors = [], []
    with tempfile.TemporaryDirectory(prefix='np-lf-parity-') as directory:
        local = Path(directory)/'npscorer_lf.py'; local.write_bytes(lf)
        spec = importlib.util.spec_from_file_location('np_lf_checked', local)
        scorer = importlib.util.module_from_spec(spec); spec.loader.exec_module(scorer)
        for pid, expected, ec in zip(pids, cached, confidence):
            mol = Chem.MolFromSmiles(pool.iloc[int(pid)].smiles)
            original = npscorer.scoreMolWConfidence(mol, weights)
            normalized = scorer.scoreMolWConfidence(mol, weights)
            errors.append(max(abs(original.nplikeness-expected), abs(normalized.nplikeness-expected)))
            conf_errors.append(max(abs(original.confidence-ec), abs(normalized.confidence-ec)))
    require(max(errors) == 0 and max(conf_errors) == 0, '200-record descriptor replay differs')

    rows_path, b0_path = a.tier0/'np_rows.parquet', a.tier0/'np_b0.npz'
    require(sha(rows_path) == ROWS_SHA and sha(b0_path) == B0_SHA, 'Tier 0 package differs')
    schema = pq.read_schema(rows_path).names
    fields = ['molecule_id', 'adduct', 'ionization_mode', 'collision_energy_ev', 'precursor_mz']
    frame = pd.read_parquet(rows_path, columns=fields)
    any_energy, strata_energy = defaultdict(set), defaultdict(set)
    multi, missing, single = 0, 0, 0
    for r in frame.to_dict('records'):
        energies = np.asarray([] if r['collision_energy_ev'] is None else r['collision_energy_ev'], float).reshape(-1)
        energies = energies[np.isfinite(energies)]
        if len(energies) == 0:
            missing += 1; continue
        if len(energies) != 1:
            multi += 1; continue
        single += 1
        mid, ad, mode = r['molecule_id'], r['adduct'], str(r['ionization_mode']).lower()
        mode = 'positive' if mode in ('positive', 'pos', '1') else 'negative' if mode in ('negative', 'neg', '-1') else mode
        any_energy[mid].add(float(energies[0]))
        strata_energy[(mid, ad, mode)].add(float(energies[0]))
    same_condition = {mid for (mid, ad, mode), values in strata_energy.items() if len(values) >= 3}
    with np.load(b0_path, allow_pickle=False) as z:
        saved_fields = list(z.files)
    require(saved_fields == ['molecule_ids', 'identities', 'b0', 'offsets'], 'B0 export fields differ')
    result = dict(
        np_parity=dict(records=200, windows_source_sha256=WINDOWS_SHA, lf_source_sha256=MAC_SHA,
                       model_sha256=MODEL_SHA, difference_only_line_endings=True,
                       max_cached_descriptor_error=float(max(errors)), max_cached_confidence_error=float(max(conf_errors)),
                       sampled_pids_sha256=hashlib.sha256(np.asarray(pids, dtype='<i8').tobytes()).hexdigest(),
                       cached_descriptors_sha256=sha(descriptor), rdkit_version=rdkit.__version__,
                       actual_mac_runtime_replayed=False),
        readiness=dict(queries=int(frame.molecule_id.nunique()), measured_rows=len(frame),
                       single_energy_rows=single, multi_energy_rows=multi, missing_energy_rows=missing,
                       queries_with_three_energies_any_conditions=sum(len(v) >= 3 for v in any_energy.values()),
                       queries_with_three_energies_same_adduct_mode=len(same_condition),
                       instrument_metadata_present=any('instrument' in k.lower() for k in schema),
                       b0_export_fields=saved_fields, encoder_logits_in_export=False,
                       next_required_artifact='Opaque-query frozen encoder logits with view plan and input/model hashes'),
        no_empirical_ranking=True, no_new_encoder_run=True, no_truth_positions_read=True,
        fresh_holdout_opened=False, measured_rows_sha256=ROWS_SHA, b0_sha256=B0_SHA)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
