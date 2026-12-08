"""Publish the explicitly audited historical evidence list, without computation."""
import hashlib
import json
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = HERE / 'historical-artifacts'

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    audited = json.loads((HERE/'publication-inventory.json').read_text(encoding='utf-8'))
    records = []
    for row in audited['selected_export_candidates']:
        source = (ROOT/row['path']).resolve()
        target = (DEST/row['path']).resolve()
        if not source.is_relative_to(ROOT) or not target.is_relative_to(DEST.resolve()):
            raise ValueError('Export path escaped its declared root')
        expected = row['sha256']
        if sha(source) != expected:
            raise ValueError('Audited source changed: '+row['path'])
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        if sha(target) != expected:
            raise ValueError('Copy changed bytes')
        records.append(dict(source=row['path'], published=target.relative_to(HERE).as_posix(),
                            sha256=expected, bytes=target.stat().st_size, reason=row['reason']))
    (DEST/'manifest.json').write_text(json.dumps(dict(schema=1, files=records),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(files=len(records),bytes=sum(r['bytes'] for r in records))))

if __name__ == '__main__':
    main()
