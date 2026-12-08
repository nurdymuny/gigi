"""Download an open, pinned MassBank release, with no Kaggle credentials."""
import argparse
import datetime
import hashlib
import json
import urllib.request
from pathlib import Path

RECORD = 'https://zenodo.org/api/records/24082491'
EXPECTED_MD5 = 'd82fe03140b1d86f1cddf59577ef5bad'

def hashes(path):
    md5, sha256 = hashlib.md5(), hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            md5.update(chunk)
            sha256.update(chunk)
    return md5.hexdigest(), sha256.hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, default=Path('data/massbank-2026.11'))
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(RECORD, timeout=60) as response:
        metadata = json.load(response)
    files = metadata['files']
    if len(files) != 1 or files[0]['checksum'] != 'md5:' + EXPECTED_MD5:
        raise ValueError('Pinned release contents changed; review before downloading')
    item = files[0]
    destination = a.output / 'MassBank-data-2026.11.zip'
    if not destination.exists():
        partial = destination.with_suffix('.zip.partial')
        with urllib.request.urlopen(item['links']['self'], timeout=120) as response, partial.open('wb') as output:
            for chunk in iter(lambda: response.read(8 * 1024 * 1024), b''):
                output.write(chunk)
        actual_md5, _ = hashes(partial)
        if actual_md5 != EXPECTED_MD5 or partial.stat().st_size != item['size']:
            raise ValueError('Download checksum or size mismatch; partial file retained')
        partial.replace(destination)
    actual_md5, sha256 = hashes(destination)
    if actual_md5 != EXPECTED_MD5 or destination.stat().st_size != item['size']:
        raise ValueError('Existing file differs from pinned release')
    manifest = dict(source=RECORD, doi='10.5281/zenodo.24082491', version='2026.11',
        downloaded_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        file=destination.name, bytes=destination.stat().st_size,
        md5=actual_md5, sha256=sha256, checksum_verified=True,
        license_note='Zenodo deposit: CC BY 4.0. Preserve and audit individual record LICENSE fields.',
        scope='Independent open MassBank benchmark, not the Kaggle CASMI competition data.')
    (a.output / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (a.output / 'zenodo-metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    print(json.dumps(manifest, indent=2))

if __name__ == '__main__':
    main()
