"""Read-only SCJ implementation probes using invented inputs, no corpora or services."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scj', type=Path, default=Path('C:/Users/nurdm/OneDrive/Documents/shadow_clone_jutsu'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        raise ValueError('output exists; preserve the original receipt')
    paths = [args.scj / 'scj' / p for p in ('schemas.py', 'config.py', 'spes.py', 'geodesic/metric.py')]
    before = {str(p.relative_to(args.scj)): digest(p) for p in paths}
    # Avoid executing SCJ package initialization or any corpus/CLI entry point.
    package = types.ModuleType('scj')
    package.__path__ = [str(args.scj / 'scj')]
    sys.modules['scj'] = package
    from scj.schemas import Function
    from scj.spes import SPESAnalyzer

    def function(name, calls):
        return Function(name, 'synthetic', name, 1., (0, 1), calls=calls)

    before_patch = function('pre', ['consume'])
    after_patch = function('post', ['validate_size', 'consume'])
    reversed_order = function('candidate', ['consume', 'validate_size'])
    analyzer = SPESAnalyzer()
    good = analyzer.analyze(reversed_order, before_patch, after_patch, pcode_ops=['guard before use'])
    bad = analyzer.analyze(reversed_order, before_patch, after_patch, pcode_ops=['use before guard'])
    substring = analyzer.analyze(function('substring', ['not_validate_size_actually']), before_patch, after_patch)
    empty = analyzer.analyze(reversed_order, before_patch, before_patch)
    parity = dict(opposite_pcode_verdicts=[good.parity_verdict.value, bad.parity_verdict.value],
        reversed_call_order_verdict=good.parity_verdict.value,
        substring_only_verdict=substring.parity_verdict.value,
        empty_reference_verdict=empty.parity_verdict.value)
    assert parity == dict(opposite_pcode_verdicts=['match', 'match'],
        reversed_call_order_verdict='match', substring_only_verdict='match',
        empty_reference_verdict='inconclusive')

    # Force the implementation's NumPy fallback: no optional GPU initialization.
    sys.modules['cupy'] = None
    path = args.scj / 'scj/geodesic/metric.py'
    spec = importlib.util.spec_from_file_location('scj_metric_probe', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    np.random.seed(1729)
    metric = module.HyperVMetric(module.MetricConfig(input_dim=2, hidden_dim=4, device='cpu'))
    x = np.zeros(2, dtype=np.float32)
    distances = {str(steps): float(metric.geodesic_distance(x, x, steps=steps)[0]) for steps in (10, 20)}
    assert np.isclose(distances['10'], .001, atol=1e-9)
    assert np.isclose(distances['20'], .002, atol=1e-9)
    assert distances['20'] > distances['10'] > 0
    after = {str(p.relative_to(args.scj)): digest(p) for p in paths}
    assert before == after
    result = dict(scope='synthetic implementation diagnostics, not a molecular benchmark',
        scj_source_sha256=before, probe_sha256=digest(Path(__file__)),
        spes=parity, metric_identical_point_distance_by_steps=distances,
        source_files_unchanged=True, no_molecular_measurements_read=True,
        no_holdout_read=True, no_saved_weights_loaded=True, no_network_or_hunt_calls=True,
        limitation='Documents the inspected implementation; these probes do not assess security findings or chemistry accuracy.')
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
