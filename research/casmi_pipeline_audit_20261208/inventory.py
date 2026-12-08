"""Snapshot project source and enumerate functions without executing it."""
from pathlib import Path
import ast
import hashlib
import json
import shutil

HERE = Path(__file__).resolve().parent
GIGI = HERE.parents[1]
CASMI = GIGI.parent / 'voracity-casmi26'
OLD = GIGI / 'research/layered_joint_ranking_20261207'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def collect():
    records = []
    for root, label, patterns in (
        (CASMI, 'casmi', ('casmi/*.py', 'scripts/*.py')),
        (GIGI, 'gigi', ('research/layered_joint_ranking_20261207/*.py',
                        'research/candidate_evidence_fingerprint_20261207/*.py',
                        'research/fragment_f3_20261207/*.py',
                        'research/casmi_submission_readiness_20261207/*.py',
                        'research/casmi_submission_readiness_20261207/baseline-v1/*.py',
                        'research/casmi_submission_readiness_20261207/baseline-v1/cpu-runtime-parity-work/casmi_public_frozen/*.py',
                        'research/candidate_spectrum_compatibility_20261207/*.py',
                        'research/precursor_consistency_20261207/*.py')),
    ):
        for path in sorted({p for pattern in patterns for p in root.glob(pattern)}):
            relative = path.relative_to(root).as_posix()
            tree = ast.parse(path.read_text(encoding='utf-8-sig'))
            destination = HERE / 'local-work/source-snapshot' / label / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                if sha(destination) != sha(path):
                    raise RuntimeError('Preserved source differs: '+str(path))
            else:
                shutil.copyfile(path, destination)
            functions = []
            class Visitor(ast.NodeVisitor):
                def __init__(self): self.parents=[]
                def visit_ClassDef(self, node):
                    self.parents.append(node.name);self.generic_visit(node);self.parents.pop()
                def visit_FunctionDef(self, node):
                    functions.append(dict(name='.'.join(self.parents+[node.name]),
                        line=node.lineno,end_line=node.end_lineno,
                        docstring=ast.get_docstring(node),
                        arguments=[a.arg for a in node.args.args]))
                    self.parents.append(node.name);self.generic_visit(node);self.parents.pop()
                visit_AsyncFunctionDef=visit_FunctionDef
            Visitor().visit(tree)
            imports=[]
            for node in ast.walk(tree):
                if isinstance(node,ast.Import):imports += [a.name for a in node.names]
                elif isinstance(node,ast.ImportFrom):imports.append('.'*node.level+(node.module or ''))
            records.append(dict(root=label,path=relative,absolute_path=str(path),sha256=sha(path),
                lines=len(path.read_text(encoding='utf-8-sig').splitlines()),
                functions=functions,imports=sorted(set(imports)),
                runtime_status='not inferred from import; see runtime trace and upstream report'))
    artifacts={}
    for rel in ['local-work/full-v4/feature-freeze.json','local-work/full-v4/census.json',
                'local-work/ranking-v4/ranking-freeze.json','local-work/ranking-v4/results.json',
                'local-work/ranking-v4/audit.json']+[f'local-work/ranking-v4/fold-{i}.json' for i in range(5)]:
        artifacts[str(OLD/rel)]=sha(OLD/rel)
    result=dict(scope='project source catalog, not a claim every file executes',
                source_files=len(records),functions=sum(len(r['functions']) for r in records),
                records=records,preserved_artifacts=artifacts,holdout_measurements_read=False)
    output=HERE/'source-inventory.json'
    if output.exists() and json.loads(output.read_text())!=result:
        previous=json.loads(output.read_text())
        current={r['absolute_path']:r for r in records}
        if previous['preserved_artifacts']!=artifacts or any(current.get(r['absolute_path'])!=r for r in previous['records']):
            raise RuntimeError('Previously inventoried source or evidence changed')
        archived=HERE/'local-work/source-inventory-initial.json'
        if not archived.exists():shutil.copyfile(output,archived)
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    lines=['# Source and function catalog','',
           'This is a static inventory, not evidence that every prototype executes. '
           'The runtime trace and audit reports identify the active path.','']
    for record in records:
        path=record['absolute_path'].replace('\\','/')
        lines += [f"## {record['root']}/{record['path']}",'',f"SHA-256: `{record['sha256']}`",'',
                  '| Function | Source line | Declared purpose |','|---|---:|---|']
        for f in record['functions']:
            purpose=(f['docstring'] or 'No docstring; behavior reviewed in the stage report.').splitlines()[0].replace('|','/')
            lines.append(f"| `{f['name']}` | [{f['line']}]({path}:{f['line']}) | {purpose} |")
        lines.append('')
    (HERE/'FUNCTION_CATALOG.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','preserved_artifacts')},indent=2))


if __name__=='__main__':collect()
