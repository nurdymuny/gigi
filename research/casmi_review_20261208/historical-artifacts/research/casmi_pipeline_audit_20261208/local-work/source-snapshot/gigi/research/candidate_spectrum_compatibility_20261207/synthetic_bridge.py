"""Synthetic-only integration of the compatibility ledger and frozen solvers.

No measured data loader, fit, candidate retrieval or ranking benchmark is used.
The numerical target is a declared algorithm's returned graph score, not the
optimal graph score and not a probability of molecular identity.
"""
import argparse
import ast
from dataclasses import replace
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
sys.path.insert(0, str(WORK))
from casmi.fragment_score import Graph, Node, Problem
from casmi.fragment_search import solve
from casmi.f2_fragment_oracle import certify_strict
from compatibility import build_ledger, interval_bounds, strict_preference

METHODS = ('greedy', 'voracity', 'milp')
KAPPA = .5
LAMBDA_M = .5
BUDGETS = dict(heuristic_assignment_limit=100000, milp_node_limit=100000, milp_seconds=60.)
H = 1.007276
ADDUCTS = {'[M+H]+': (1, 1, H, 1), '[M-H]-': (1, 1, -H, -1),
           '[M+Na]+': (1, 1, 22.989218, 1)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen_sources():
    first_path = WORK / 'evidence/fragment-explanation/implementation-freeze.json'
    second_path = WORK / 'evidence/fragment-f2/feature-freeze.json'
    first, second = json.loads(first_path.read_text()), json.loads(second_path.read_text())
    targets = ('casmi/fragment_score.py', 'casmi/fragment_search.py', 'tests/test_fragments.py')
    hashes = {}
    for name in targets:
        hashes[name] = sha(WORK / name)
        if hashes[name] != first['sources'][name.replace('/', '\\')]:
            raise ValueError('original fixture/search source changed: ' + name)
    name = 'casmi/f2_fragment_oracle.py'
    hashes[name] = sha(WORK / name)
    if hashes[name] != second['sources'][name.replace('/', '\\')]:
        raise ValueError('frozen scaled MILP source changed')
    # Compile only the planted function, never import its data-reading test class.
    tree = ast.parse((WORK / 'tests/test_fragments.py').read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'fixture')
    space = dict(Graph=Graph, Node=Node)
    exec(compile(ast.Module(body=[node], type_ignores=[]), '<frozen-fixture-only>', 'exec'), space)
    return dict(source_sha256=hashes, f0_freeze_sha256=sha(first_path),
                f2_freeze_sha256=sha(second_path), original_fixture_sha256=space['fixture']().digest)


def pair_trap():
    return Graph((.4, .6), tuple(sorted((
        Node('p', 0, 2 ** -.5, True), Node('d', 0, 0, True),
        Node('c', 1, 0, False, ('p',)), Node('a', 1, 2 ** -.5, True)), key=lambda n: n.id)))


def fixed_score(value):
    if not 0 < value < 1:
        if value == 0:
            return Graph((1.,), ())
        if value == 1:
            return Graph((1.,), (Node('root', 0, 0., True),))
        raise ValueError('planted score range')
    return Graph((value, 1 - value), (Node('root', 0, 0., True),))


def spectrum(identifier, neutral, adduct='[M+H]+'):
    n, z, delta, sign = ADDUCTS[adduct]
    return dict(row_id=identifier, precursor_mz=(neutral * n + delta) / z,
                adduct=adduct, ionization_mode='positive' if sign > 0 else 'negative')


def _dispatch(graph, method):
    if method == 'milp':
        return certify_strict(graph, KAPPA, LAMBDA_M,
            time_limit=BUDGETS['milp_seconds'], node_limit=BUDGETS['milp_node_limit'])
    return solve(graph, method, KAPPA, LAMBDA_M,
        limit=BUDGETS['heuristic_assignment_limit'], expected_hash=graph.digest)


def score_graph(graph, method, *, expected_hash):
    if graph.digest != expected_hash:
        raise ValueError('shared graph hash mismatch before dispatch')
    if method not in METHODS:
        raise ValueError('unknown method')
    result = _dispatch(graph, method)
    score = result['score']
    if score is None or not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError('normalized algorithm output outside [0,1]')
    if abs(Problem(graph, KAPPA, LAMBDA_M).score(result['assignment']) - score) > 1e-12:
        raise ValueError('independent returned-assignment score mismatch')
    if method == 'milp' and not result['certified']:
        raise ValueError('synthetic MILP did not certify its tiny planted graph')
    return result


def run_case(candidate_ids, candidate_masses, spectra, graphs):
    ledger = build_ledger(candidate_ids, candidate_masses, spectra, ADDUCTS)
    spectrum_ids = ledger['spectrum_ids']
    ns = len(spectrum_ids)
    methods = {}
    graph_hashes = {cell: graph.digest for cell, graph in graphs.items()}
    for method in METHODS:
        scores, bounds, calls, states = {}, {}, [], {}
        objective_id = f'normalized_algorithm_output:{method}:kappa=.5:lambda=.5:assignment100000:milp100000/60s'
        for ci, cid in enumerate(candidate_ids):
            values = [None] * ns
            state = ['not_computed'] * ns
            for si, sid in enumerate(spectrum_ids):
                if not ledger['metadata_eligible'][ci][si]:
                    continue
                graph = graphs.get((cid, sid))
                if graph is None:
                    continue
                result = score_graph(graph, method, expected_hash=graph_hashes[(cid, sid)])
                values[si] = result['score']
                state[si] = 'scored'
                calls.append(dict(candidate_id=cid, spectrum_id=sid, graph_sha256=graph.digest,
                    kappa=KAPPA, lambda_m=LAMBDA_M, budgets=dict(BUDGETS), solver_result=result))
            scores[cid] = values
            states[cid] = state
            bounds[cid] = interval_bounds(values, spectrum_ids, objective_id=objective_id)
        dominates = []
        for i, left in enumerate(candidate_ids):
            for right in candidate_ids[i + 1:]:
                preference = strict_preference(bounds[left], bounds[right])
                if preference == 'left':
                    dominates.append([left, right])
                elif preference == 'right':
                    dominates.append([right, left])
        methods[method] = dict(scores=scores, graph_state=states,
            bounds={cid: {key: bounds[cid][key] for key in ('lower', 'upper')} for cid in candidate_ids},
            interval_receipts=bounds, dominates=dominates, calls=calls,
            candidate_ids=list(candidate_ids), spectrum_ids=list(spectrum_ids),
            weights=next(iter(bounds.values()))['normalized_weights'], objective_id=objective_id,
            target='normalized_algorithm_output', probability_of_true_identity=False,
            interval_certifies_optimal_graph_score=False)
    return dict(ledger=ledger, methods=methods)


def run_examples():
    frozen_sources()
    candidate_ids, masses = ['A', 'B'], [500., 500.004]
    rows = [spectrum('s0', 500.002), spectrum('s1', 500.008)]
    graph = pair_trap()
    # The forbidden cell has a tempting valid graph to make a dispatch leak visible.
    graphs = {('A', 's0'): graph, ('A', 's1'): fixed_score(1.),
              ('B', 's0'): fixed_score(.7), ('B', 's1'): fixed_score(.7)}
    linked = run_case(candidate_ids, masses, rows, graphs)
    bare = replace(graph, nodes=tuple(replace(node, parents=()) for node in graph.nodes))
    without = run_case(candidate_ids, masses, rows, graphs | {('A', 's0'): bare})
    unsupported = run_case(['A'], [500.], [spectrum('s0', 500., '[M+Na]+')], {('A', 's0'): fixed_score(1.)})
    zero = run_case(['A'], [500.], [spectrum('s0', 500.)], {('A', 's0'): fixed_score(0.)})
    uncomputed = run_case(['A'], [500.], [spectrum('s0', 500.)], {})
    complete = run_case(candidate_ids, [500., 500.], [spectrum('s0', 500.), spectrum('s1', 500.)],
        {('A', 's0'): fixed_score(.9), ('A', 's1'): fixed_score(.1),
         ('B', 's0'): fixed_score(.7), ('B', 's1'): fixed_score(.7)})
    return dict(linked=linked, without_relationship=without, unsupported=unsupported,
                zero=zero, uncomputed=uncomputed, complete=complete)


def controls():
    source = (HERE / 'synthetic_bridge.py').read_text(encoding='utf-8')
    surface, controller = source.split('\ndef controls():', 1)
    mutants = {
        'relationship_removed': ("Node('c', 1, 0, False, ('p',))", "Node('c', 1, 0, False, ())", 'test_actual_pair_mechanism_improves_assignment'),
        'eligibility_guard_removed': ("if not ledger['metadata_eligible'][ci][si]:", "if False:", 'test_dispatch_is_never_called_for_outside_or_unsupported_cells'),
        'unknown_imputed_zero': ('values = [None] * ns', 'values = [0.] * ns', 'test_missingness_cannot_become_available_only_perfect_score'),
        'voracity_replaced_by_greedy': ('return solve(graph, method, KAPPA, LAMBDA_M,', "return solve(graph, 'greedy', KAPPA, LAMBDA_M,", 'test_actual_pair_mechanism_improves_assignment'),
        'graph_identity_guard_removed': ('if graph.digest != expected_hash:', 'if False:', 'test_nonidentical_shared_graph_hash_refused'),
        'actual_search_budget_changed': ("limit=BUDGETS['heuristic_assignment_limit']", 'limit=1', 'test_actual_solver_arguments_match_declared_budgets'),
    }
    local = HERE / 'local-work'
    local.mkdir(exist_ok=True)
    logdir = local / 'bridge-controls'
    logdir.mkdir(exist_ok=True)

    def run(label, module_dir):
        driver = ('import sys,unittest;sys.path[:0]=[' + repr(str(module_dir)) + ',' + repr(str(HERE)) + '];'
                  'import test_synthetic_bridge as t;'
                  'r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(t));'
                  'sys.exit(not r.wasSuccessful())')
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, '-B', '-c', driver], env=env, text=True, capture_output=True, timeout=120)
        output = result.stdout + result.stderr
        path = logdir / f'{label}.txt'
        path.write_text(output, encoding='utf-8')
        return result.returncode, output, dict(exit_code=result.returncode, log_sha256=sha(path), log=str(path.relative_to(HERE)))

    code, _, baseline = run('baseline', HERE)
    if code:
        raise RuntimeError('intact bridge tests failed')
    outcomes = {}
    for name, (old, new, target) in mutants.items():
        if surface.count(old) != 1:
            raise ValueError('nonunique source mutation: ' + name)
        with tempfile.TemporaryDirectory(prefix='bridge-mutant-', dir=local) as temp:
            mutated = surface.replace(old, new) + '\ndef controls():' + controller
            (Path(temp) / 'synthetic_bridge.py').write_text(mutated, encoding='utf-8')
            code, output, evidence = run(name, Path(temp))
            killed = code != 0 and ('FAIL: ' + target) in output
            if not killed:
                raise RuntimeError('targeted mutation survived or failed for a different reason: ' + name)
            outcomes[name] = dict(evidence, killed=True, targeted_assertion=target)
    code, _, restored = run('restored', HERE)
    if code:
        raise RuntimeError('restored bridge tests failed')
    result = dict(baseline_pass=True, restored_pass=True, test_count=10, mutants=outcomes,
        baseline=baseline, restored=restored,
        sources={name: sha(HERE / name) for name in ('synthetic_bridge.py', 'test_synthetic_bridge.py', 'compatibility.py')},
        prior_source_verification=frozen_sources(), no_real_data_read=True,
        tdd_initial_red='Before bridge implementation, unittest discovery failed with ModuleNotFoundError: synthetic_bridge; no solver/data run occurred.',
        mutations_were_isolated_copies=True, prior_sources_modified=False)
    (HERE / 'bridge-controls.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--controls', action='store_true')
    args = parser.parse_args()
    if args.controls:
        receipt = controls()
        print(json.dumps(dict(tests=receipt['test_count'], killed_mutants=len(receipt['mutants']))))
    examples = run_examples()
    frozen = frozen_sources()
    if examples['linked']['methods']['greedy']['calls'][0]['graph_sha256'] != frozen['original_fixture_sha256']:
        raise ValueError('bridge fixture differs from original frozen F0 fixture')
    result = dict(scope='planted synthetic integration only; no molecular ranking or real-data inference',
        source_sha256=sha(__file__), compatibility_sha256=sha(HERE / 'compatibility.py'), frozen=frozen,
        test_sha256=sha(HERE / 'test_synthetic_bridge.py'), budgets=BUDGETS,
        budget_units_note='Heuristics count distinct assignment evaluations; MILP counts branch-and-bound nodes with a time ceiling. These are declared separate limits, not equal CPU work.',
        interval_target='Normalized algorithm output; heuristic points are not optimal-score certificates or identity probabilities.',
        true_identity_labels_used=False, real_data_read=False, fresh_holdout_sealed=True,
        no_new_ranking_fit=True, examples=examples)
    if (HERE / 'bridge-controls.json').exists():
        result['controls_sha256'] = sha(HERE / 'bridge-controls.json')
    (HERE / 'bridge-results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(json.dumps({method: dict(score=examples['linked']['methods'][method]['scores']['A'][0],
        partial_interval=examples['linked']['methods'][method]['bounds']['A'],
        dominates=examples['linked']['methods'][method]['dominates']) for method in METHODS}, indent=2))


if __name__ == '__main__':
    main()
