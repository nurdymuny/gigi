"""Bounded metadata/structure inspection of the twelve already opened missing cases."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
sys.path.insert(0, str(WORK))
from casmi.ranking import canonical_identity


def main():
    prior = json.loads((HERE / 'coverage-diagnosis.json').read_text())
    groups = json.loads((CACHE / 'pilot-v1/groups.json').read_text())
    missing = [int(x['opaque_id'].split('-')[1]) for x in prior['missing_answer_cases'] if x['retained_measured_rows']]
    targets = {groups[i]['key'] for i in missing}
    meta = pd.read_parquet(CACHE / 'pilot-v1/spectra.parquet', columns=['official_key', 'row_id', 'precursor_mz', 'adduct', 'ionization_mode'])
    identities = pd.read_parquet(CACHE / 'baseline/official-train-identities.parquet', columns=['smiles', 'official_key'])
    identities = identities[identities.official_key.isin(targets)]
    pool = pd.read_parquet(CACHE / 'baseline/assets/casmi26-v2-pool/pool_meta.parquet', columns=['key', 'smiles', 'mass', 'formula', 'pid'])
    spec = importlib.util.spec_from_file_location('inspect_chem', CACHE / 'baseline/assets/casmi26-v3-models/code/casmi/chem.py')
    chem = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chem)
    results = []
    for i in missing:
        key = groups[i]['key']
        rows = meta[meta.official_key == key].sort_values('row_id').groupby('ionization_mode', sort=True).head(8)
        witness = pool[pool.smiles.isin(identities.loc[identities.official_key == key, 'smiles']) | pool['key'].eq(key)]
        valid = chem.neutral_mass(rows.precursor_mz, rows.adduct)
        details = []
        for p, row in witness.iterrows():
            mol = Chem.MolFromSmiles(row.smiles)
            components = Chem.GetMolFrags(mol, asMols=True)
            details.append(dict(index=int(p), pid=int(row.pid), stored_mass=float(row.mass), stored_formula=row.formula,
                calculated_formula=rdMolDescriptors.CalcMolFormula(mol),
                rdkit_exact_mass=Descriptors.ExactMolWt(mol), formal_charge=Chem.GetFormalCharge(mol),
                components=[dict(formula=rdMolDescriptors.CalcMolFormula(c),mass=Descriptors.ExactMolWt(c),charge=Chem.GetFormalCharge(c)) for c in components],
                raw_key_equals=bool(row['key'] == key), independent_canonical_matches=canonical_identity(row.smiles) == key))
        results.append(dict(opaque_id=f'dev-{i:04d}', observed=[dict(row_id=int(r.row_id), precursor_mz=float(r.precursor_mz),
            adduct=r.adduct, mode=r.ionization_mode, neutral_mass=float(m)) for (_, r), m in zip(rows.iterrows(), valid)],
            witnesses=details))
    (HERE / 'local-work/coverage-metadata-inspection.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
