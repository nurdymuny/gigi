"""Run the pinned official metric's doctests and compare local identities/scores."""
import doctest
import hashlib
import importlib.util
import json
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.ranking import canonical_identity
from casmi.evaluation import molecule_scores
path = ROOT / 'outputs/public-baseline/metric/casmi-mean-reciprocal-rank.source.py'
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == 'fc59be0b4ecf7c0c0b5589998710536506f61bf54c5fa5b241dcc6b7929a6069'
spec = importlib.util.spec_from_file_location('official_casmi_metric', path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
result = doctest.testmod(module)
assert result.failed == 0 and result.attempted > 0, result
module.install_dependencies()
cases = [('CCO', ['CCO']), ('c1ccccc1', ['CCO', 'c1ccccc1']),
         ('CCO', ['COC'] * 24 + ['CCO']), ('CCO', ['COC'] * 25),
         ('C=C(C)C1CCC2CCC(=O)C=C2C1', ['C=C(C)[C@@H]1CCC2CCC(=O)C=C2C1']),
         ('CC(=O)C', ['C=C(O)C']), ('CC(=O)O', ['CC(=O)[O-]'])]
rows = []
for i, (answer, guesses) in enumerate(cases):
    for s in [answer] + guesses:
        assert canonical_identity(s) == module.canonicalize_smiles_to_ik14(s), s
    reference = module.score(pd.DataFrame({'molecule_id': [str(i)], 'smiles': [answer]}),
                             pd.DataFrame({'molecule_id': [str(i)], 'smiles': [';'.join(guesses)]}), 'molecule_id')
    local = molecule_scores({str(i): canonical_identity(answer)},
                            {str(i): [canonical_identity(s) for s in guesses]})[str(i)]
    assert local == reference, (answer, local, reference)
    rows.append(dict(case=i, local=local, official=reference))
out = ROOT / 'evidence/metric-parity'
out.mkdir(parents=True, exist_ok=True)
report = dict(official_source_sha256=digest, official_doctests=result.attempted,
              failed=result.failed, comparisons=rows, rdkit='2026.03.3')
(out / 'results.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
