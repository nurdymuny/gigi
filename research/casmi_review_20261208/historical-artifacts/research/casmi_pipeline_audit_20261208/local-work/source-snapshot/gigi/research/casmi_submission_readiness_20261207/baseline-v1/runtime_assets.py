"""Explicit, hashed assets for offline inference; no research or label loader."""
from __future__ import annotations

import hashlib
import importlib
import json
import shutil
import sys
import types
from pathlib import Path


def sha256(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load_manifest(path, expected_sha256):
    if sha256(path) != expected_sha256:
        raise ValueError('manifest SHA-256 mismatch')
    return json.loads(Path(path).read_text(encoding='utf-8'))


def resolve_kaggle_root(input_root, dataset):
    owner, slug = dataset.split('/')
    base = Path(input_root)
    choices = [base / 'datasets' / owner / slug, base / slug]
    found = [p for p in choices if p.is_dir()]
    if len(found) != 1:
        raise ValueError(f'missing or ambiguous dataset mount: {dataset}; {found}')
    return found[0]


def verify_assets(manifest, roots):
    result = {}
    for name, spec in manifest['assets'].items():
        root = Path(roots[spec['root']]).resolve()
        path = (root / spec['path']).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f'asset path escapes declared root: {name}')
        if not path.is_file() or path.stat().st_size != spec['size']:
            raise ValueError(f'asset missing or size mismatch: {name}')
        if sha256(path) != spec['sha256']:
            raise ValueError(f'asset SHA-256 mismatch: {name}')
        result[name] = path
    return result


def import_helpers(verified, writable_root):
    """Copy only four authenticated modules so Numba can cache on read-only mounts."""
    target = Path(writable_root) / 'casmi_public_frozen'
    target.mkdir(parents=True, exist_ok=True)
    for name in ['chem', 'fpnet', 'spectra', 'frag']:
        source = verified['code_' + name]
        destination = target / (name + '.py')
        shutil.copyfile(source, destination)
        if sha256(destination) != sha256(source):
            raise ValueError('copied source mismatch: ' + name)
    package_name = 'casmi_public_frozen'
    for module in list(sys.modules):
        if module == package_name or module.startswith(package_name + '.'):
            del sys.modules[module]
    package = types.ModuleType(package_name)
    package.__path__ = [str(target)]
    sys.modules[package_name] = package
    return [importlib.import_module(package_name + '.' + name)
            for name in ['chem', 'fpnet', 'spectra', 'frag']]
