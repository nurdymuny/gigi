"""Verify the approved private notebook upload without running notebook cells."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
local_path = root / 'casmi_inference_scaffold.ipynb'
remote_path = root / 'notebook-readback/voracity-casmi-spectrum-relationships.ipynb'
metadata_path = root / 'notebook-readback/kernel-metadata.json'
local = json.loads(local_path.read_text(encoding='utf-8'))
remote = json.loads(remote_path.read_text(encoding='utf-8'))
metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
assert len(local['cells']) == len(remote['cells']) == 5
code_cells = 0
markdown_changes = []
for index, (expected, actual) in enumerate(zip(local['cells'], remote['cells'])):
    assert expected['cell_type'] == actual['cell_type']
    source = ''.join(actual['source'])
    if actual['cell_type'] == 'code':
        assert source == ''.join(expected['source']), ('code changed on upload', index)
        compile(source, f'private_notebook_cell_{index}', 'exec')
        assert actual['execution_count'] is None and actual['outputs'] == []
        code_cells += 1
    elif source != ''.join(expected['source']):
        markdown_changes.append(index)
assert metadata['is_private'] is True
assert metadata['enable_internet'] is False
assert metadata['competition_sources'] == ['enveda-CASMI26-molecule-id-mass-spectra']
assert metadata['dataset_sources'] == metadata['model_sources'] == []
receipt = dict(
    notebook_url='https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships/edit',
    private=True, internet=False, official_competition_attached=True,
    exact_code_cell_matches=code_cells, code_cells_compile=True,
    all_code_cells_unexecuted=True, markdown_cells_normalized_by_kaggle=markdown_changes,
    inference_adapter_present=False, frozen_model_present=False, prediction_submission=False,
    files_sha256={str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in (local_path, remote_path, metadata_path)},
)
(root / 'notebook-readback-verification.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
