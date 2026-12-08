"""Nested development CV; never accesses reserved fresh measurements or labels."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '4'
os.environ['OMP_NUM_THREADS'] = '4'
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy import sparse
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.bit_fit import Dataset, prepare_training, fit_correction, predict
from casmi.evaluation import paired_interval
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26/bits-v1/development'
OUT = ROOT / 'evidence/bit-dense-gate'
PENALTIES = [.001, .01, .1, 1.]


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def fold_order(groups, seed):
    return sorted(range(len(groups)), key=lambda i: hashlib.sha256(f'{seed}:{groups[i]["key"]}'.encode()).hexdigest())


def load():
    manifest = json.loads((CACHE / 'manifest.json').read_text())
    for name, digest in manifest['files'].items():
        if sha(CACHE / name) != digest:
            raise ValueError('bit input changed: ' + name)
    import pandas as pd
    reserved_path = ROOT / 'evidence/bit-holdout/reservation.csv'
    assert sha(reserved_path) == manifest['reservation_sha256']
    groups = json.loads((CACHE / 'groups.json').read_text())
    assert not (set(pd.read_csv(reserved_path).official_key) & {g['key'] for g in groups})
    layout = np.load(CACHE / 'layout.npz')
    return Dataset(groups, layout['lengths'], layout['baseline']), {name: sparse.load_npz(CACHE / (name + '.npz')) for name in ['bits', 'base8', 'context32']}


def main():
    started = time.perf_counter()
    data, matrices = load()
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / 'results.json').exists():
        raise ValueError('completed development gate exists; do not overwrite')
    freeze = dict(protocol_sha256=sha(ROOT / 'docs/BIT_LEVEL_PROTOCOL.md'),
                  source_sha256=sha(Path(__file__)), fitting_source_sha256=sha(ROOT / 'casmi/bit_fit.py'),
                  numerics_source_sha256=sha(ROOT / 'casmi/bit_experiment.py'),
                  inputs_sha256=sha(CACHE / 'manifest.json'), penalties=PENALTIES,
                  seeds=list(range(2026120610, 2026120614)))
    frozen = OUT / 'freeze.json'
    if frozen.exists() and json.loads(frozen.read_text()) != freeze:
        raise ValueError('frozen development experiment changed')
    frozen.write_text(json.dumps(freeze, indent=2) + '\n')
    all_runs = []
    for repeat, seed in enumerate(freeze['seeds']):
        order = fold_order(data.groups, seed)
        for fold in range(5):
            path = OUT / f'repeat-{repeat}-fold-{fold}.json'
            if path.exists():
                all_runs.append(json.loads(path.read_text())); continue
            test = order[fold::5]; train = [i for j, i in enumerate(order) if j % 5 != fold]
            inner_order = sorted(train, key=lambda i: hashlib.sha256(f'inner:{seed}:{fold}:{data.groups[i]["key"]}'.encode()).hexdigest())
            hold = inner_order[:int(np.ceil(len(train) * .2))]; fit = inner_order[len(hold):]
            record = dict(repeat=repeat, fold=fold, train=[data.groups[i]['key'] for i in train],
                          inner_validation=[data.groups[i]['key'] for i in hold],
                          test=[data.groups[i]['key'] for i in test], models={},
                          scores={'fpnet_merged': data.scores(data.baseline, test)})
            for name, matrix in matrices.items():
                prep = prepare_training(data, matrix, fit)
                validation = {}
                for penalty in PENALTIES:
                    model = fit_correction(prep, penalty)
                    validation[penalty] = float(np.mean(list(data.scores(predict(model, matrix, data.baseline), hold).values())))
                selected = min(PENALTIES, key=lambda p: (-validation[p], -p))
                model = fit_correction(prepare_training(data, matrix, train), selected)
                record['scores'][name] = data.scores(predict(model, matrix, data.baseline), test)
                model_dir = CACHE / 'models'; model_dir.mkdir(exist_ok=True)
                model_path = model_dir / f'{name}-{repeat}-{fold}.npz'
                np.savez_compressed(model_path, coefficients=model['coefficients'], scale=model['scale'], beta=model['beta'])
                record['models'][name] = {k: v for k, v in model.items() if k not in ['coefficients', 'scale']}
                record['models'][name].update(validation=validation, model_sha256=sha(model_path))
                print(f'repeat {repeat + 1}/4 fold {fold + 1}/5 {name}: completed, penalty={selected}', flush=True)
            path.write_text(json.dumps(record, indent=2) + '\n'); all_runs.append(record)
    per = {}
    for name in ['fpnet_merged', *matrices]:
        values = {g['key']: [] for g in data.groups}
        for record in all_runs:
            for key, value in record['scores'][name].items():
                values[key].append(value)
        assert all(len(v) == 4 for v in values.values())
        per[name] = {k: float(np.mean(v)) for k, v in values.items()}
    comparisons = {name: paired_interval(per['bits'], per[name]) for name in ['fpnet_merged', 'base8', 'context32']}
    result = dict(mrr={name: float(np.mean(list(v.values()))) for name, v in per.items()},
                  comparisons=comparisons, promising=all(comparisons[name]['interval'][0] > 0 for name in ['base8', 'context32']),
                  molecules=len(data.groups), repeats=4, folds=5, fresh_evaluation_accessed=False,
                  elapsed_seconds=time.perf_counter() - started,
                  interpretation='Development evidence only; bootstrap conditions on correlated fitted CV models, not full refit uncertainty.')
    (OUT / 'per-molecule.json').write_text(json.dumps(per, indent=2) + '\n')
    (OUT / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
