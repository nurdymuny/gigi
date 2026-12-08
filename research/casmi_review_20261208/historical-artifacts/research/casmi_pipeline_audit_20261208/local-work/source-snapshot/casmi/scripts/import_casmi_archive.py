"""Verify and extract the user-downloaded CASMI archive to a local data cache."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import zipfile

EXPECTED = {'train.parquet', 'test.parquet', 'sample_submission.csv'}

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('archive', type=Path)
    p.add_argument('--output', type=Path, default=Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26/data/raw')
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    archive_hash = digest(a.archive)
    records = []
    with zipfile.ZipFile(a.archive) as archive:
        members = archive.infolist()
        if len(members) != len(EXPECTED) or {m.filename for m in members} != EXPECTED:
            raise ValueError('Unexpected archive members; review before extracting')
        for member in members:
            target = a.output / member.filename
            partial = target.with_suffix(target.suffix + '.partial')
            h = hashlib.sha256()
            if target.exists():
                # Verify the source member CRC and bytes before reusing a cache.
                with archive.open(member) as stream:
                    for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
                        h.update(chunk)
                if target.stat().st_size != member.file_size or digest(target) != h.hexdigest():
                    raise ValueError(f'Existing cache differs: {member.filename}')
            else:
                with archive.open(member) as stream, partial.open('xb') as output:
                    for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b''):
                        output.write(chunk)
                        h.update(chunk)
                if partial.stat().st_size != member.file_size:
                    raise ValueError(f'Extracted size differs: {member.filename}')
                partial.replace(target)
            records.append(dict(file=member.filename, bytes=member.file_size,
                sha256=h.hexdigest(), zip_crc32=f'{member.CRC:08x}', zip_crc_verified=True))
            print('Verified', member.filename, member.file_size, flush=True)
    manifest = dict(source='User-downloaded official CASMI competition archive',
        source_url='https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data',
        verified_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        archive_name=a.archive.name, archive_bytes=a.archive.stat().st_size,
        archive_sha256=archive_hash, files=records,
        scope='Local checksums and ZIP CRC verified; no publisher SHA-256 was supplied.')
    (a.output / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Saved source-manifest.json', flush=True)

if __name__ == '__main__':
    main()
