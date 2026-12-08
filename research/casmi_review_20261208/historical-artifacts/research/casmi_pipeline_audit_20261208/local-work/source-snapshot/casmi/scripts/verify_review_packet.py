"""Verify exported ZIP in an isolated folder and prove input corruption is caught."""
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / 'outputs/voracity-casmi-review.zip'
REPORT = ROOT / 'evidence/review-packet-verification'


def main():
    REPORT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='review-verify-', dir=ROOT / 'outputs') as directory:
        destination = Path(directory).resolve()
        assert destination.is_relative_to((ROOT / 'outputs').resolve())
        with zipfile.ZipFile(ARCHIVE) as archive:
            for name in archive.namelist():
                if not (destination / name).resolve().is_relative_to(destination):
                    raise ValueError('Archive member escapes extraction directory')
            assert archive.testzip() is None
            archive.extractall(destination)
        packet = destination / 'voracity-casmi-review'
        command = [sys.executable, '-I', str(packet / 'replay_inputs.py')]
        intact = subprocess.run(command, cwd=destination, capture_output=True, text=True)
        (REPORT / 'intact.txt').write_text(intact.stdout + intact.stderr, encoding='utf-8')
        assert intact.returncode == 0 and 'PASS: all six' in intact.stdout, intact.stderr
        target = packet / 'inputs/groups.json'
        original = target.read_bytes()
        target.write_bytes(original + b'\n')
        corrupted = subprocess.run(command, cwd=destination, capture_output=True, text=True)
        (REPORT / 'corrupted.txt').write_text(corrupted.stdout + corrupted.stderr, encoding='utf-8')
        assert corrupted.returncode != 0 and 'Review input checksum mismatch: inputs/groups.json' in corrupted.stderr
        target.write_bytes(original)
        restored = subprocess.run(command, cwd=destination, capture_output=True, text=True)
        (REPORT / 'restored.txt').write_text(restored.stdout + restored.stderr, encoding='utf-8')
        assert restored.returncode == 0 and 'PASS: all six' in restored.stdout, restored.stderr
    with ARCHIVE.open('rb') as handle:
        digest = hashlib.file_digest(handle, 'sha256').hexdigest()
    report = dict(archive_sha256=digest, archive_bytes=ARCHIVE.stat().st_size,
                  extracted_replay_passed=True, corruption_refused=True, restored_replay_passed=True,
                  note='Review-package integrity control; not an additional chemistry experiment.')
    (REPORT / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
