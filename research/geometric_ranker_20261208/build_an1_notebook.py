"""Build private amendment-1 notebook only after corrected gate and parity pass."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for name in ('original','keys','gate','out'):
        ap.add_argument('--'+name,type=Path,required=True)
    a = ap.parse_args()
    assert not a.out.resolve().is_relative_to(HERE.parents[1]), 'private notebook outside public repo'
    historical = json.loads((HERE/'an1-notebook-build.json').read_text())
    nb_path = a.original/'casmi-b0-an1-analogs.ipynb'
    meta_path = a.original/'kernel-metadata.json'
    assert sha(nb_path.read_bytes()) == historical['notebook_sha256']
    assert sha(meta_path.read_bytes()) == historical['kernel_metadata_sha256']
    gate = json.loads((a.gate/'results.json').read_text())
    parity = json.loads((a.gate/'parity/results.json').read_text())
    freeze = json.loads((a.gate/'FREEZE.json').read_text())
    assert gate['rule']['probe'] and gate['C0_pass']
    assert parity['queries'] == 250 and parity['all_identities_exact'] and parity['all_rankings_exact']
    for name,digest in freeze['sources'].items():
        assert sha((HERE/name).read_bytes()) == digest, 'source changed since scored gate'
    nb,meta = json.loads(nb_path.read_bytes()),json.loads(meta_path.read_bytes())
    source = ''.join(nb['cells'][1]['source'])
    tree = ast.parse(source)
    nodes = {n.targets[0].id:n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
    files = json.loads(ast.literal_eval(nodes['FILES'].value.args[0]))
    for name,digest in historical['embedded_files'].items():
        assert sha(files[name].encode()) == digest
    keys = a.keys.read_bytes()
    assert sha(keys) == historical['embedded_files']['an1_np_fold_keys.json']
    assert len(json.loads(keys)) == 265
    files['an1_np_fold_keys.json'] = keys.decode()
    for name in ('an1_core.py','an1_kaggle.py'):
        files[name] = (HERE/name).read_bytes().decode()
    digests = {name:sha(body.encode()) for name,body in files.items()}
    for name in historical['b0_files_identical']:
        assert digests[name] == historical['embedded_files'][name]
    lines = source.splitlines(keepends=True)
    for name,replacement in sorted([
        ('FILES','FILES = json.loads('+repr(json.dumps(files))+')\n'),
        ('EXPECTED','EXPECTED = '+repr(digests)+'\n')],key=lambda pair:nodes[pair[0]].lineno,reverse=True):
        n = nodes[name]
        lines[n.lineno-1:n.end_lineno] = [replacement]
    nb['cells'][1]['source'] = ''.join(lines).splitlines(keepends=True)
    nb['cells'][0]['source'] = ['# PRIVATE — AN1 amendment 1\n',
        'Corrected gate and all-query identity, feature, score and ranking parity passed.\n',
        'Shared generator: merged-view parents, R1 polarity checks, arm-specific cap. No fitting.\n']
    for cell in nb['cells']:
        if cell['cell_type'] == 'code':
            compile(''.join(cell['source']),'<notebook>','exec')
            cell['execution_count'] = None
            cell['outputs'] = []
    assert meta['is_private'] and meta['enable_gpu'] and not meta['enable_internet']
    a.out.mkdir(parents=True,exist_ok=False)
    (a.out/nb_path.name).write_text(json.dumps(nb,indent=2)+'\n',encoding='utf-8',newline='\n')
    (a.out/meta_path.name).write_bytes(meta_path.read_bytes())
    receipt = dict(notebook_sha256=sha((a.out/nb_path.name).read_bytes()),
                   kernel_metadata_sha256=sha(meta_path.read_bytes()),embedded_files=digests,
                   b0_files_identical=historical['b0_files_identical'],
                   gate_sha256=sha((a.gate/'results.json').read_bytes()),
                   parity_sha256=sha((a.gate/'parity/results.json').read_bytes()))
    (a.out/'build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',newline='\n')
    print(json.dumps(receipt,indent=2))


if __name__ == '__main__':
    main()
