"""Verify the published review copies using Python's standard library only.

Run after cloning GIGI: python research/casmi_review_20261208/verify_review_snapshot.py
No original Windows workspace, numerical packages, data cache or GPU is needed.
This checks bytes against the published manifests, not scientific conclusions.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import sys
import tempfile


class VerificationError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise VerificationError(message)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read_manifest(path):
    require(path.is_file(), 'Missing manifest: ' + str(path))
    try:
        value = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeError) as exc:
        raise VerificationError('Invalid JSON manifest: ' + str(path)) from exc
    require(isinstance(value, dict) and value.get('schema') == 1,
            'Unsupported manifest schema: ' + str(path))
    return value


def resolve_copy(root, relative, prefix):
    require(isinstance(relative, str) and bool(relative), 'Missing published relative path')
    pure = PurePosixPath(relative)
    require(bool(pure.parts) and not pure.is_absolute() and not PureWindowsPath(relative).drive
            and '\\' not in relative and '..' not in pure.parts
            and pure.parts[0] == prefix,
            'Published path escapes expected snapshot: ' + relative)
    path = (root / relative).resolve()
    try:
        path.relative_to(root.resolve())
        path.relative_to((root / prefix).resolve())
    except ValueError as exc:
        raise VerificationError('Published path leaves snapshot through a link: ' + relative) from exc
    return path


def verify_entries(root, entries, path_key, prefix, seen=None):
    require(isinstance(entries, list), 'Manifest file list must be an array')
    seen = set() if seen is None else seen
    count = total_bytes = 0
    for entry in entries:
        require(isinstance(entry, dict), 'Manifest file entry must be an object')
        relative = entry.get(path_key)
        path = resolve_copy(root, relative, prefix)
        require(path not in seen, 'Duplicate published file: ' + relative)
        seen.add(path)
        expected = entry.get('sha256')
        expected_bytes = entry.get('bytes')
        require(isinstance(expected, str) and re.fullmatch('[0-9a-f]{64}', expected) is not None,
                'Invalid SHA-256 for ' + relative)
        require(type(expected_bytes) is int and expected_bytes >= 0,
                'Invalid byte count for ' + relative)
        require(path.is_file(), 'Missing published file: ' + relative)
        actual_bytes = path.stat().st_size
        require(actual_bytes == expected_bytes,
                'Changed byte count: {} (expected {}, found {})'.format(relative, expected_bytes, actual_bytes))
        actual = sha256(path)
        require(actual == expected,
                'Changed SHA-256: {} (expected {}, found {})'.format(relative, expected, actual))
        count += 1
        total_bytes += actual_bytes
    return dict(files=count, bytes=total_bytes)


def verify(review_root):
    review_root = Path(review_root).resolve()
    casmi_path = review_root / 'casmi-source-manifest.json'
    casmi = read_manifest(casmi_path)
    seen = set()
    original = verify_entries(review_root, casmi.get('files'), 'destination_path', 'casmi_source', seen)
    generated = verify_entries(review_root, casmi.get('generated_files'), 'path', 'casmi_source', seen)
    require(original['files'] == casmi.get('tracked_files_included')
            and original['bytes'] == casmi.get('tracked_bytes_included'),
            'CASMI manifest totals disagree with its file entries')
    layered_root = review_root.parent / 'layered_geometry_ranker_20261208'
    layered_path = layered_root / 'review-artifacts' / 'manifest.json'
    layered = read_manifest(layered_path)
    exported = verify_entries(layered_root, layered.get('files'), 'published', 'review-artifacts')
    historical_path = review_root / 'historical-artifacts' / 'manifest.json'
    historical = read_manifest(historical_path)
    history = verify_entries(review_root, historical.get('files'), 'published', 'historical-artifacts')
    return dict(
        verified=True,
        casmi_original=original,
        casmi_generated=generated,
        layered_export=exported,
        historical_export=history,
        total_files=original['files'] + generated['files'] + exported['files'] + history['files'],
        total_bytes=original['bytes'] + generated['bytes'] + exported['bytes'] + history['bytes'],
        manifests_sha256=dict(casmi=sha256(casmi_path), layered=sha256(layered_path), historical=sha256(historical_path)),
        casmi_source_commit=casmi.get('source_commit'),
        layered_status=layered.get('status'),
        completed_method_folds=len(layered.get('completed_method_folds', [])),
        expected_method_folds=layered.get('expected_method_folds'),
        scope='Published-copy byte integrity only; no model fitting or scientific-result validation',
        original_workspace_required=False,
        third_party_packages_required=False,
    )


def self_test():
    """Exercise refusal paths exclusively inside a fresh temporary directory."""
    with tempfile.TemporaryDirectory(prefix='casmi-review-check-') as directory:
        root = Path(directory)
        path = root / 'casmi_source' / 'fixture.txt'
        path.parent.mkdir()
        path.write_bytes(b'original')
        entry = dict(destination_path='casmi_source/fixture.txt', bytes=8, sha256=sha256(path))
        verify_entries(root, [entry], 'destination_path', 'casmi_source')
        path.write_bytes(b'changed!')  # Same length: the hash, not size, must reject it.
        try:
            verify_entries(root, [entry], 'destination_path', 'casmi_source')
        except VerificationError as exc:
            require('SHA-256' in str(exc), 'Corruption did not reach the hash check')
        else:
            raise VerificationError('Self-test failed: corrupted bytes were accepted')
        path.unlink()
        try:
            verify_entries(root, [entry], 'destination_path', 'casmi_source')
        except VerificationError as exc:
            require('Missing published file' in str(exc), 'Missing file did not reach the expected refusal')
        else:
            raise VerificationError('Self-test failed: missing file was accepted')
        for relative in ('../outside.txt', 'casmi_source/../../outside.txt', 'C:/outside.txt'):
            try:
                resolve_copy(root, relative, 'casmi_source')
            except VerificationError:
                pass
            else:
                raise VerificationError('Self-test failed: escaped path was accepted')
    return dict(intact_accepted=True, same_length_corruption_refused=True,
                missing_file_refused=True, escaped_paths_refused=3,
                actual_snapshot_modified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review-root', type=Path, default=Path(__file__).resolve().parent,
                        help='Central review folder; defaults to the folder containing this script')
    parser.add_argument('--self-test', action='store_true',
                        help='Also demonstrate corruption/missing-file refusals using temporary files')
    args = parser.parse_args()
    try:
        checks = self_test() if args.self_test else None
        result = verify(args.review_root)
        if checks is not None:
            result['temporary_controls'] = checks
        print(json.dumps(result, indent=2))
    except (VerificationError, OSError) as exc:
        print('REVIEW SNAPSHOT VERIFICATION FAILED: ' + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
