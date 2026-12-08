"""Deterministic, label-blind independent graph audit; writes graph_* only."""
import os
os.environ['NUMBA_DISABLE_JIT'] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import sys
sys.dont_write_bytecode = True
import ast
from collections import Counter
from copy import deepcopy
import gzip
import hashlib
import importlib.util
from itertools import combinations
import json
import math
from pathlib import Path
import time
import types
import numpy as np
from graph_reference import Reconstruction, match_all, validate_graph

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'layered_joint_ranking_20261207'
F3 = HERE.parent/'fragment_f3_20261207'
WORK = Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
BANK = OLD/'local-work/full-v4'


def sha(path):
    with Path(path).open('rb') as stream: return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))


def write(name, data):
    assert name.startswith('graph_')
    (HERE/name).write_text(json.dumps(data, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def load_module(name, path, replacement=None):
    source = Path(path).read_text(encoding='utf-8')
    if replacement:
        before, after = replacement
        assert source.count(before) == 1, (name, before, source.count(before))
        source = source.replace(before, after)
    module = types.ModuleType(name); module.__file__ = str(path); sys.modules[name] = module
    exec(compile(source, str(path), 'exec'), module.__dict__)
    return module


def near(a, b, tolerance=1e-8):
    assert math.isfinite(float(a)) and math.isfinite(float(b)) and abs(a-b) <= tolerance, (a, b, a-b)


def node(peak, fragment, rho=0., root=True, parents=()):
    return dict(id=f'{peak:03d}:{fragment:06d}:2', peak=peak, rho=float(rho), root=root, parents=list(parents))


def observation(nodes, weights, energy=10., condition=None):
    return dict(graph=dict(weights=list(weights), nodes=sorted(nodes, key=lambda n:n['id']), provenance='independent-fixture'),
                stratum=condition or ['[M+H]+', 'positive', 'fixture-instrument', 'fixture-source'],
                raw_energy=[energy] if energy is not None else [])


def selected_archives():
    census = read(BANK/'census.json')
    assert census['queries'] == 1280 and census['graphs_checked'] == 451872
    wanted = ['v_better_g', 'v_equals_g', 'milp_better_v', 'pair_move', 'budget_exhausted', 'numerical_refusal', 'unresolved']
    found = {}
    # Read existing solver receipts only; no labels or new raw graphs used to select.
    for r in census['records']:
        p = BANK/r['joint_trace_file']
        with gzip.open(p, 'rt', encoding='utf-8') as stream:
            for line in stream:
                e = json.loads(line)
                categories = []
                if 'greedy' in e:
                    g, v, m = e['greedy'], e['voracity'], e['milp']
                    if v['score'] > g['score']+1e-8: categories.append('v_better_g')
                    else: categories.append('v_equals_g')
                    if m['score'] > v['score']+1e-8: categories.append('milp_better_v')
                    if v['accepted_pair_moves']: categories.append('pair_move')
                    if g['exhausted'] or v['exhausted']: categories.append('budget_exhausted')
                if e.get('attempted') and not e.get('certified'):
                    categories.append('numerical_refusal' if e['milp'].get('status') == 'numerical_refusal' else 'unresolved')
                for category in categories:
                    if category not in found:
                        found[category] = dict(query=r['index'], candidate=e['candidate_index'], entry=e, query_receipt=r)
                if all(k in found for k in wanted): break
        if all(k in found for k in wanted): break
    assert all(k in found for k in wanted)
    missing = next(r for r in census['records'] if r['common_spectra'] == 0)
    incompatible = next(r for r in census['records'] if r['common_spectra'] > 0 and not r['eligible'])
    write('graph_selection.json', dict(rule='first lexicographic archived query/candidate for each predeclared behavior; no labels',
          bank_census_sha256=sha(BANK/'census.json'), selected=found, missing_query=missing, incompatible_query=incompatible,
          selected_before_raw_graph_reads=True, no_holdout_measurements=True))
    return found, missing, incompatible


def raw_case(qi, ci):
    energy_path = F3/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    trace_path = F3/'cache/full/queries'/f'{qi:04d}.jsonl.gz'
    receipt = read(F3/'energy-v2/cache/full/queries'/f'{qi:04d}.json')
    assert sha(energy_path) == receipt['features_sha256'] and sha(trace_path) == receipt['trace_sha256']
    with np.load(energy_path, allow_pickle=False) as data:
        strata = data['strata'].tolist(); row_ids = data['row_ids'].tolist()
        offsets, values = data['raw_energy_offsets'], data['raw_energy_values']
        energies = [values[offsets[s]:offsets[s+1]].tolist() for s in range(len(strata))]
        assert data['source_indices'].tolist() == receipt['common_indices']
    with gzip.open(trace_path, 'rt', encoding='utf-8') as stream:
        header = json.loads(next(stream)); cells = []
        assert header['row_ids'] == row_ids and header['strata'] == strata
        for line in stream:
            item = json.loads(line)
            if item['candidate_index'] == ci: cells.append(item)
            if item['candidate_index'] > ci: break
    assert len(cells) == receipt['common_spectra']
    observations = []
    for s, cell in enumerate(cells):
        assert cell['source_index'] == receipt['common_indices'][s] and cell['pid'] == header['pids'][ci]
        assert validate_graph(cell['graph']) == cell['graph_sha256']
        measured = next(r for r in header['spectra'] if r['source_index'] == cell['source_index'])
        expected_weights = np.sqrt(measured['intensity']); expected_weights /= expected_weights.sum()
        assert np.allclose(expected_weights, cell['graph']['weights'], atol=1e-14, rtol=0.)
        observations.append(dict(graph=cell['graph'], stratum=strata[s], raw_energy=energies[s], spectrum_id=row_ids[s]))
    return observations, cells, dict(trace_sha256=sha(trace_path), energy_sha256=sha(energy_path), graph_sha256=[c['graph_sha256'] for c in cells])


def equivalent(reference, actual):
    assert reference.node_ids == actual.node_ids
    assert np.max(np.abs(reference.unary-actual.unary), initial=0.) < 1e-14
    assert len(reference.terms) == len(actual.factors)
    for t, f in zip(reference.terms, actual.factors):
        assert t.kind == f.kind and t.coefficient == f.coefficient
        assert t.left == tuple(zip(f.left_indices, f.left_values)) and t.right == tuple(zip(f.right_indices, f.right_values))


def real_replays(joint, search, chosen, missing, incompatible):
    results = []; seen = set()
    for category, case in chosen.items():
        key = case['query'], case['candidate']
        if key in seen: continue
        seen.add(key); print('raw replay', category, key, flush=True)
        observations, cells, sources = raw_case(*key)
        reference = Reconstruction(observations); actual = joint.build(observations)
        equivalent(reference, actual)
        assert reference.components() == joint.components(actual)
        old = case['entry']; ledgers = {}
        for method in ('greedy', 'voracity', 'milp'):
            if method in old:
                ledger = reference.ledger(old[method]['assignment'])
                near(ledger['score'], old[method]['score']); near(ledger['score'], reference.factor_score(old[method]['assignment']))
                assert all(-1e-10 <= x <= 1+1e-8 for x in ledger['identity_by_pair']+ledger['energy_by_pair'])
                assert -1e-10 <= ledger['score'] <= 1.5+1e-8
                ledgers[method] = ledger
        singles, unlinked_singles = [], []
        for cell, observation_ in zip(cells, observations):
            local = Reconstruction([observation_], beta=0., gamma=0.)
            ids = {n['id']: i for i, n in enumerate(observation_['graph']['nodes'])}
            for method in ('greedy', 'voracity', 'milp'):
                result = cell['results'][method]
                near(local.ledger([ids[k] for k in result['assignment']])['score'], result['score'])
            singles.append(cell['results']['milp']['score'])
            bare = deepcopy(observation_)
            for n in bare['graph']['nodes']: n['parents'] = []
            bare_reference = Reconstruction([bare], beta=0., gamma=0.)
            unlinked = cell['results']['no_edges']
            near(bare_reference.ledger([ids[k] for k in unlinked['assignment']])['score'], unlinked['score'])
            peak_best = {}
            for n in bare['graph']['nodes']:
                w = bare['graph']['weights'][n['peak']]
                peak_best[n['peak']] = max(peak_best.get(n['peak'],0.),w*(1-.5*n['rho']**2-.5*(not n['root'])))
            near(math.fsum(peak_best.values()),unlinked['score'])
            unlinked_singles.append(unlinked['score'])
        separable = sum(singles)/len(singles)
        unlinked = sum(unlinked_singles)/len(unlinked_singles)
        with np.load(BANK/'queries'/f'{key[0]:04d}.npz',allow_pickle=False) as arrays:
            near(float(arrays['separable'][key[1]]),separable)
            near(float(arrays['unlinked'][key[1]]),unlinked)
            for method in ledgers: near(float(arrays[method][key[1]]),ledgers[method]['score'])
        independent = reference.solve_milp(seconds=12.)
        if independent['certified'] and old['certified']: near(independent['score'], old['milp']['score'])
        if independent['certified']:
            assert independent['score'] >= max([separable]+[r['score'] for r in ledgers.values()])-1e-8
        assert joint.upper_bound(actual) >= max([separable]+[r['score'] for r in ledgers.values()])-1e-8
        # Reversing layers must preserve the full objective under mapped decisions.
        reversed_reference = Reconstruction(list(reversed(observations)))
        remap = {node_id: i for i, node_id in enumerate(reversed_reference.node_ids)}
        for method in ledgers:
            assignment = []
            for index in old[method]['assignment']:
                s, node_ = reference.flat[index]
                assignment.append(remap[f'{len(observations)-1-s}:{node_["id"]}'])
            near(reversed_reference.ledger(assignment)['score'], ledgers[method]['score'])
        # No slow replay of massive Python-disabled-JIT traces is needed to verify their ledgers.
        rerun = None
        if len(reference.flat) <= 1000 and 'greedy' in old:
            g, v = search.solve_both(actual, work_limit=100000)
            near(g['score'], old['greedy']['score']); near(v['score'], old['voracity']['score'])
            assert g['work'] == old['greedy']['work'] and v['work'] == old['voracity']['work']
            rerun = dict(greedy_score=g['score'], voracity_score=v['score'], greedy_work=g['work'], voracity_work=v['work'])
        results.append(dict(categories=[k for k, c in chosen.items() if (c['query'], c['candidate']) == key], query=key[0], candidate=key[1],
                            layers=len(observations), nodes=len(reference.flat), factors=len(reference.terms), components=len(reference.components()),
                            archived_certified=old['certified'], archived_status=old['milp']['status'], sources=sources, archived_ledgers=ledgers,
                            independent_milp=independent, original_separable_score=separable, original_unlinked_score=unlinked, selected_array_cells_match_trace=True,production_search_replay=rerun,
                            layer_order_score_invariant=True, factor_compilation_exact=True))
    for category, receipt in [('missing', missing), ('incompatible', incompatible)]:
        observations, cells, sources = raw_case(receipt['index'], 0)
        if not observations:
            for constructor in (Reconstruction, joint.build):
                try: constructor(observations)
                except ValueError: pass
                else: raise AssertionError('missing observation accepted')
            results.append(dict(categories=[category], query=receipt['index'], candidate=0, layers=0, refused=True, sources=sources))
        else:
            model = Reconstruction(observations); assert not model.pairs
            results.append(dict(categories=[category], query=receipt['index'], candidate=0, layers=len(observations),
                                pairs=0, observation_graphs_present=True, full_bank_joint_available=receipt['joint_available'], sources=sources))
    return results


def synthetic(joint, search, bank):
    controls = {}; comparisons = []
    parent = node(0, 1); child = node(1, 2, root=False, parents=[parent['id']])
    ancestry = [observation([parent, child], [.4, .6])]
    identity = [observation([node(0, 10, math.sqrt(.3)), node(0, 20)], [1.]),
                observation([node(0, 10, math.sqrt(.3)), node(0, 30)], [1.], 20.)]
    low = observation([node(0, 1)], [1.], 10.)
    high_parent = node(1, 1); high_child = node(0, 2, parents=[high_parent['id']])
    energy = [low, observation([high_child, high_parent], [.8, .2], 20.)]
    fixtures = [('ancestry', ancestry, {}), ('identity_pair_trap', identity, dict(beta=.3, gamma=0.)),
                ('energy_orientation', energy, dict(beta=0.))]
    for name, observations, config in fixtures:
        reference = Reconstruction(observations, **config); actual = joint.build(observations, **config)
        exact = reference.enumerate(); optimized = reference.solve_milp()
        certified = joint.certify(actual, time_limit=2.); g, v = search.solve_both(actual)
        near(exact['score'], optimized['score']); near(exact['score'], certified['score'])
        assert optimized['certified'] and certified['certified'], (name, optimized, certified)
        equivalent(reference, actual)
        comparisons.append(dict(name=name, reference_exhaustive=exact, reference_milp=optimized, production_certificate=certified,
                                greedy_score=g['score'], voracity_score=v['score']))
    near(comparisons[0]['reference_exhaustive']['score'], 1.)
    near(comparisons[1]['greedy_score'], 1.)
    near(comparisons[1]['voracity_score'], 1.15)
    near(comparisons[2]['reference_exhaustive']['score'], 1.2)
    mutants = [
        ('parent_term', OLD/'joint.py', ('if not n.root and n.parents and kappa*w>0:', 'if False:'), ancestry, {}, 1.),
        ('identity_term', OLD/'joint.py', ("add('identity',beta/len(pairs)", "add('identity',0*beta/len(pairs)"), identity, dict(beta=.3, gamma=0.), 1.15),
        ('energy_term', OLD/'joint.py', ("add('energy',gamma/len(ordered)", "add('energy',0*gamma/len(ordered)"), energy, dict(beta=0.), 1.2),
    ]
    for name, path, replacement, observations, config, expected in mutants:
        mutated = load_module('graph_mutant_'+name, path, replacement)
        got = mutated.exhaustive(mutated.build(observations, **config))['score']
        assert abs(got-expected) > 1e-8
        controls[name] = dict(killed=True, intact_expected=expected, mutated_score=got, mutation=list(replacement))
    replacement = ('        ba=-1;bb=-1;boa=-1;bob=-1;gain=EPS;complete=True', '        return value\n        ba=-1;bb=-1;boa=-1;bob=-1;gain=EPS;complete=True')
    muted = load_module('graph_mutant_pair_search', OLD/'search.py', replacement)
    p = joint.build(identity, beta=.3, gamma=0.)
    got = muted.solve(p, 'voracity')['score']; near(got, 1.)
    controls['pair_search'] = dict(killed=True, intact_expected=1.15, mutated_score=got, mutation=list(replacement))
    # Exclusivity assertion really has to reject two explanations for one peak.
    replacement = ("if len(set(self.peaks[list(chosen)]))!=len(chosen):raise ValueError('peak exclusivity violated')", 'if False: raise ValueError("removed exclusivity")')
    muted = load_module('graph_mutant_exclusivity', OLD/'joint.py', replacement)
    try: p.score([0, 1])
    except ValueError: pass
    else: raise AssertionError('intact exclusivity failed')
    invalid_score = muted.build(identity, beta=.3, gamma=0.).score([0, 1])
    controls['exclusivity_ledger'] = dict(killed=True, invalid_assignment=[0, 1], mutant_accepted_score=invalid_score, mutation=list(replacement))
    # A truly topological control: unchanged unary/root/weights, removed sole edge.
    removed = deepcopy(energy); removed[1]['graph']['nodes'][0]['parents'] = []
    near(Reconstruction(removed, beta=0.).enumerate()['score'], 1.)
    reversed_energy = deepcopy(energy); reversed_energy[0]['raw_energy'], reversed_energy[1]['raw_energy'] = [20.], [10.]
    near(Reconstruction(reversed_energy, beta=0.).enumerate()['score'], 1.)
    unknown = deepcopy(identity); unknown[1]['stratum'][2] = 'unknown'
    near(Reconstruction(unknown, beta=.3, gamma=0.).enumerate()['score'], 1.)
    mixed = deepcopy(energy); mixed[1]['raw_energy'] = [20., 30.]
    near(Reconstruction(mixed, beta=0.).enumerate()['score'], 1.)
    # Physical magnitudes are deliberately absent from the claimed objective.
    stretched = deepcopy(energy); stretched[1]['raw_energy'] = [20000.]
    near(Reconstruction(stretched, beta=0.).enumerate()['score'], 1.2)
    for observations in (ancestry, identity, energy, unknown, mixed):
        ref = Reconstruction(observations); expected = ref.enumerate()['score']
        near(Reconstruction(list(reversed(observations))).enumerate()['score'], expected)
    # All 0/1/very small budgets must account for the initial empty evaluation.
    budget_receipts = []
    for limit in (1, 2, 3, 5, 10, 30, 100):
        g, v = search.solve_both(p, work_limit=limit)
        assert g['work'] <= limit and v['work'] <= limit and v['score'] >= g['score']-1e-12
        assert g['stage_work']['greedy'] == g['work']
        assert sum(v['stage_work'].values()) == v['work']
        budget_receipts.append(dict(limit=limit, greedy=g['score'], voracity=v['score'], greedy_work=g['work'], voracity_work=v['work']))
    # Three simultaneous identity changes improve the objective while every
    # singleton/pair loses: independently exposes the pair-search limitation.
    triple_observations = [observation([node(0,10,math.sqrt(.3)),node(0,20+s)], [1.],10.+s*10) for s in range(3)]
    triple_reference = Reconstruction(triple_observations,beta=.2,gamma=0.)
    triple_exact = triple_reference.enumerate(); near(triple_exact['score'],1.05)
    triple_g, triple_v = search.solve_both(joint.build(triple_observations,beta=.2,gamma=0.))
    near(triple_g['score'],1.); near(triple_v['score'],1.)
    # Row order is objective-invariant, but a finite partial scan is not.
    first = search.solve(joint.build(energy,beta=0.),work_limit=2)
    reversed_first = search.solve(joint.build(list(reversed(energy)),beta=0.),work_limit=2)
    near(first['score'],.5); near(reversed_first['score'],.4)
    assert first['exhausted'] and reversed_first['exhausted']
    # Exact component coupling must include cross-layer factors.
    replacement = ('        variables=factor.left_indices+factor.right_indices', "        if factor.kind=='identity':continue\n        variables=factor.left_indices+factor.right_indices")
    muted = load_module('graph_mutant_components', OLD/'joint.py', replacement)
    split_components = muted.components(p)
    assert split_components != joint.components(p)
    rejected = False
    for component in split_components:
        try: joint.restrict(p,component)
        except ValueError: rejected = True
    assert rejected
    controls['component_cross_layer_union'] = dict(killed=True,intact_components=len(joint.components(p)),mutant_components=len(split_components),partial_factor_rejected=True,mutation=list(replacement))
    # A random independently generated family, with direct enumeration as authority.
    rng = np.random.default_rng(418235); random_max_error = 0.; random_checks = 0
    for case in range(40):
        layers = []
        for s in range(2+(case%2)):
            w = rng.uniform(.1, 1., 2); w /= w.sum(); nodes = []
            for peak in range(2):
                for alias in range(1+(case%2)):
                    parent_ids = [n['id'] for n in nodes if n['peak'] < peak and rng.random() < .5]
                    nodes.append(node(peak, peak*3+alias, rng.uniform(-1, 1), bool(rng.random() < .5), parent_ids))
            layers.append(observation(nodes, w.tolist(), 10.+10*s))
        ref = Reconstruction(layers); actual = joint.build(layers); equivalent(ref, actual)
        exact = ref.enumerate(); candidate = ref.solve_milp(); original = joint.certify(actual, time_limit=2.)
        assert candidate['certified'] and original['certified']
        error = max(abs(exact['score']-candidate['score']), abs(exact['score']-original['score']))
        random_max_error = max(random_max_error, error); near(error, 0.)
        assert ref.components() == joint.components(actual)
        assert joint.upper_bound(actual) >= exact['score']-1e-10
        for component in joint.components(actual): joint.restrict(actual, component)
        g, v = search.solve_both(actual, work_limit=1000)
        assert g['score'] <= exact['score']+1e-8 and g['score'] <= v['score']+1e-8 and v['score'] <= exact['score']+1e-8
        for answer in (g, v): near(answer['score'], ref.ledger(answer['assignment'])['score'])
        random_checks += 1
    # common_available is fail-closed, including prefix and no-rescue validation.
    assert bank.common_available(True, [True, True], [True, True])
    assert not bank.common_available(True, [True, False, False], [True, True, False])
    assert not bank.common_available(False, [False], [False])
    malformed = [(True, [True, False, True], [True, True, True]), (True, [False, True], [False, True]), (False, [True], [True])]
    for args in malformed:
        try: bank.common_available(*args)
        except AssertionError: pass
        else: raise AssertionError('malformed availability accepted')
    return dict(fixtures=comparisons, source_removal_controls=controls, random_exhaustive_cases=random_checks,
                random_maximum_objective_error=random_max_error, budgets=budget_receipts,
                topology_changes_score_with_unchanged_unary=True, energy_order_changes_score=True,
                energy_magnitude_ignored=True, unknown_and_mixed_energy_disable_pairs=True,
                layer_permutation_optimum_invariant=True, common_fallback_checks_passed=True,
                three_layer_trap=dict(exact_score=triple_exact['score'],greedy_score=triple_g['score'],voracity_score=triple_v['score'],voracity_exhausted=triple_v['exhausted']),
                bounded_search_layer_order=dict(work_limit=2,original_score=first['score'],reversed_score=reversed_first['score'],exact_score=1.2,reason='partial scan canonical IDs use input layer positions'))


def matching_tests():
    from casmi.fragment_graph import Fragment, build_graph, match_mask, valid_loss
    from casmi.f2_fragment_graph import Prepared, build_indexed, precursor_consistent
    chem = types.SimpleNamespace(PROTON=1.007276466621)
    frag = types.SimpleNamespace(H_MASS=1.00782503223)
    fragments = (Fragment((0,1,2), (), (('C',3),('H',8)), 44.06260025784, 44.063),
                 Fragment((0,1), (0,), (('C',2),('H',5)), 29.03912516115, 29.039),
                 Fragment((1,), (0,1), (('C',1),('H',2)), 14.01565006446, 14.016),
                 Fragment((2,), (1,), (('C',1),('H',3)), 15.02347509669, 15.023),
                 Fragment((0,1), (1,), (('C',2),('H',5)), 29.03912516115, 29.039))
    bonds = ((1,2), (0,1)); prepared = Prepared(fragments, bonds, frag)
    rng = np.random.default_rng(556821); trials = []; total_nodes = 0
    for polarity in (1., -1.):
        adduct = '[M+H]+' if polarity > 0 else '[M-H]-'
        mz = []
        for f in fragments:
            for shift in range(-2,3):
                target = float(np.float32(f.rounded))+polarity*chem.PROTON+shift*frag.H_MASS
                mz.extend([target, target-.01, target+.01, np.nextafter(target+.01, np.inf), target+.0101])
        mz = np.array(mz); intensity = rng.uniform(.01, 50, len(mz))
        explicit = match_all([f.rounded for f in fragments], mz, polarity*chem.PROTON, frag.H_MASS)
        slow, slow_records = build_graph(fragments,bonds,mz,intensity,adduct,chem,frag)
        indexed, indexed_records = build_indexed(prepared,mz,intensity,adduct,chem,frag)
        expected = [(x.id, x.peak, x.rho) for x in slow.nodes]
        assert expected == explicit and [(x.id,x.peak,x.rho) for x in indexed.nodes] == explicit
        assert slow.nodes == indexed.nodes and slow.weights == indexed.weights and slow.digest == indexed.digest
        mask = match_mask(np.array(sorted({float(np.float32(f.rounded)) for f in fragments})), mz, [polarity*chem.PROTON], frag.H_MASS)
        assert set(np.flatnonzero(mask)) == {peak for _, peak, _ in explicit}
        # Independent ancestry predicates: atom inclusion, one additional cut,
        # composition nonnegativity with shifts, and strictly decreasing exact mass.
        for pn, p in enumerate(fragments):
            for cn, c in enumerate(fragments):
                for ps in range(-2,3):
                    for cs in range(-2,3):
                        added = set(c.cuts)-set(p.cuts)
                        expected_loss = set(c.atoms)<set(p.atoms) and set(p.cuts)<set(c.cuts) and len(added)==1
                        if expected_loss:
                            a,b = bonds[next(iter(added))]
                            expected_loss &= a in p.atoms and b in p.atoms
                            pc,cc = dict(p.composition),dict(c.composition)
                            pc['H'] = pc.get('H',0)+ps; cc['H'] = cc.get('H',0)+cs
                            expected_loss &= all(cc.get(el,0)>=0 and pc.get(el,0)>=cc.get(el,0) for el in set(pc)|set(cc))
                            expected_loss &= p.mass+ps*frag.H_MASS > c.mass+cs*frag.H_MASS
                        assert bool(expected_loss) == valid_loss(p,c,ps,cs,bonds,frag.H_MASS)
        total_nodes += len(explicit)
        trials.append(dict(adduct=adduct, measured_peaks=len(mz), matched_explanations=len(explicit), graph_sha256=slow.digest,
                           duplicate_mass_aliases_retained=True, direct_and_indexed_exact_match=True))
    assert precursor_consistent([100., 100.0005],100.) and not precursor_consistent([100.1],100.)
    return dict(trials=trials, total_explanation_matches=total_nodes, ancestry_predicates_checked=2*len(fragments)**2*25,
                matching_float32_rounding_retained=True, inclusive_boundary_neighbors_exercised=True)


def enumeration_tests():
    """Compare bond-cut generator with independently implemented BFS on known molecules."""
    from casmi.fragment_graph import enumerate_fragments, unique_masses, Refusal
    base = Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26/baseline/assets/casmi26-v3-models/code/casmi')
    package = types.ModuleType('graph_upstream'); package.__path__ = [str(base)]; sys.modules['graph_upstream'] = package
    chem = load_module('graph_upstream.chem',base/'chem.py'); frag = load_module('graph_upstream.frag',base/'frag.py')
    results = []
    for smiles in ('C','CCO','C1CC1','CC(C)C','C1=CC=CC=C1'):
        mol = chem._rdkit()['Chem'].MolFromSmiles(smiles)
        bonds = [(b.GetBeginAtomIdx(),b.GetEndAtomIdx()) for b in mol.GetBonds()]
        expected = [(tuple(range(mol.GetNumAtoms())),())]
        for first in range(len(bonds)):
            for cuts in [(first,)]+[(first,second) for second in range(first+1,len(bonds))]:
                adjacency = [set() for _ in range(mol.GetNumAtoms())]
                for bi,(a,b) in enumerate(bonds):
                    if bi not in cuts: adjacency[a].add(b); adjacency[b].add(a)
                todo = set(range(mol.GetNumAtoms())); parts = []
                while todo:
                    component, frontier = set(), {min(todo)}
                    while frontier:
                        component |= frontier
                        frontier = set.union(set(),*(adjacency[i] for i in frontier))-component
                    todo -= component; parts.append(tuple(sorted(component)))
                if len(parts)>1: expected.extend((atoms,cuts) for atoms in parts)
        actual, actual_bonds = enumerate_fragments(smiles,chem,frag)
        assert [(x.atoms,x.cuts) for x in actual] == expected and actual_bonds == tuple(bonds)
        for fragment in actual:
            composition = Counter(); mass = 0.
            for ai in fragment.atoms:
                atom = mol.GetAtomWithIdx(ai); composition[atom.GetSymbol()] += 1; composition['H'] += atom.GetTotalNumHs()
                mass += chem.MASS[atom.GetSymbol()]+atom.GetTotalNumHs()*chem.MASS['H']
            assert fragment.composition == tuple(sorted(composition.items()))
            near(fragment.mass,mass,1e-12)
            near(fragment.rounded,math.floor(mass*1000+.5)/1000 if bonds else mass,1e-12)
        assert np.array_equal(unique_masses(actual),frag.fragments_for_smiles(smiles))
        results.append(dict(smiles=smiles,atoms=mol.GetNumAtoms(),bonds=len(bonds),fragment_aliases=len(actual),unique_masses=len(unique_masses(actual))))
    try: enumerate_fragments('CCO',chem,frag,max_out=1)
    except Refusal: pass
    else: raise AssertionError('enumeration limit should refuse, never truncate')
    return dict(molecules=results,independent_bfs_exact=True,limit_refusal=True,upstream_source_sha256={str(base/name):sha(base/name) for name in ('chem.py','frag.py')})


def main():
    started = time.perf_counter(); sys.path.insert(0,str(WORK)); sys.path.insert(0,str(OLD))
    joint = load_module('joint', OLD/'joint.py'); search = load_module('graph_production_search', OLD/'search.py'); bank = load_module('graph_production_bank', OLD/'bank.py')
    sources = [OLD/'joint.py',OLD/'search.py',OLD/'bank.py', WORK/'casmi/fragment_graph.py',WORK/'casmi/f2_fragment_graph.py',WORK/'casmi/fragment_score.py',HERE/'graph_reference.py',HERE/'graph_audit.py']
    hashes = {str(p):sha(p) for p in sources}
    chosen, missing, incompatible = selected_archives()
    print('selected', {k:(v['query'],v['candidate']) for k,v in chosen.items()}, flush=True)
    controls = synthetic(joint,search,bank); print('synthetic controls complete',flush=True)
    matching = matching_tests(); print('matching controls complete',flush=True)
    enumeration = enumeration_tests(); print('fragment enumeration controls complete',flush=True)
    replays = real_replays(joint,search,chosen,missing,incompatible)
    for p in sources: assert sha(p) == hashes[str(p)]
    receipt = dict(pass_all=True, source_sha256=hashes, selection_sha256=sha(HERE/'graph_selection.json'), synthetic=controls,
                   matching=matching, enumeration=enumeration, real_cases=replays, source_files_unchanged=True, no_production_joint_search_import_in_reference=True,
                   no_labels_used=True, no_raw_spectrum_cache_read=True, no_fresh_holdout_measurements_read=True,
                   native_gigi_engine_not_invoked=True, seconds=time.perf_counter()-started)
    write('graph_receipt.json', receipt)
    print(json.dumps(dict(pass_all=True,real_candidates=len(replays),independent_random_exhaustive_cases=controls['random_exhaustive_cases'],seconds=receipt['seconds'])),flush=True)


if __name__ == '__main__': main()
