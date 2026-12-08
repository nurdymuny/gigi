"""Copy existing run artifacts for review; never train or open measurement inputs."""
from pathlib import Path
import hashlib
import json
import shutil
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
DEST = HERE / 'review-artifacts'

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    inventory = []
    def copy(source, target):
        source = source.resolve()
        target = target.resolve()
        if not source.is_relative_to(HERE) or not target.is_relative_to(DEST.resolve()):
            raise ValueError('Review export must stay inside this research directory')
        if source.is_symlink() or target.is_symlink():
            raise ValueError('Symlinks are not review artifacts')
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        expected = digest(source)
        if digest(target) != expected:
            raise ValueError('Copy changed artifact bytes')
        inventory.append(dict(source=source.relative_to(HERE).as_posix(),
                              published=target.relative_to(HERE).as_posix(),
                              bytes=source.stat().st_size, sha256=expected))

    run = HERE / 'local-work/neural-run-v2'
    complete = sorted(p.parent.relative_to(run).as_posix()
                      for p in run.rglob('result.json'))
    for source in sorted(run.rglob('*')):
        if source.is_file() and source.suffix in ('.json', '.npz', '.pt'):
            copy(source, DEST / 'neural-run-v2' / source.relative_to(run))
    old = HERE / 'local-work/failed-v1-sources'
    if old.exists():
        for source in sorted(old.rglob('*')):
            if source.is_file() and source.suffix in ('.py', '.json', '.md'):
                copy(source, DEST / 'failed-v1-sources' / source.relative_to(old))
    for name in ('ranking-worker-a.log', 'ranking-worker-b.log',
                 'ranking-v2-worker-a.log', 'ranking-v2-worker-b.log', 'all-tests-v2.log'):
        source = HERE / name
        if source.exists():
            copy(source, DEST / 'logs' / (source.stem + '.txt'))
    report = dict(schema=1, generated_utc=datetime.now(timezone.utc).isoformat(),
                  status='stopped_by_user; interim only', completed_method_folds=complete,
                  expected_method_folds=25, source_run_sha256=digest(run/'freeze.json'),
                  files=inventory, bytes=sum(row['bytes'] for row in inventory),
                  note='Includes incomplete training checkpoints, never counted as completed results. '
                       'No raw spectra, fresh holdout inputs, external pretrained weights or fitting included.')
    (DEST/'manifest.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(files=len(inventory), bytes=report['bytes'], completed=len(complete))))

if __name__ == '__main__':
    main()
