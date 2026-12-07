"""Check the specification's nine abstract assignments; no molecular data."""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WEIGHT = {'p': .4, 'd': .4, 'c': .6, 'a': .6}
RHO2 = {'p': .5, 'd': 0., 'c': 0., 'a': .5}
FEASIBLE = [tuple(v for v in pair if v is not None)
            for pair in itertools.product([None, 'p', 'd'], [None, 'c', 'a'])]


def score(assignment, kappa=.3, edge=True, mass_penalty=.5):
    assert assignment in FEASIBLE
    unary = sum(WEIGHT[e] * (1-mass_penalty*RHO2[e]) for e in assignment)
    orphan = 'c' in assignment and not (edge and 'p' in assignment)
    return unary - kappa*orphan


def best(**kwargs):
    return max(FEASIBLE, key=lambda a: (score(a, **kwargs), -len(a), a))


def close(a, b):
    assert abs(a-b) < 1e-12, (a, b)


def main():
    incumbent = ('d', 'a')
    close(score(incumbent), .85)
    assert best() == ('p', 'c')
    close(score(best()), .9)
    neighbors = [(), ('d',), ('a',), ('p', 'a'), ('d', 'c')]
    assert all(score(a) < score(incumbent) for a in neighbors)
    close(score(best(edge=False), edge=False), .85)
    close(score(best(kappa=0), kappa=0), 1.)
    close(score(best(kappa=0, mass_penalty=0), kappa=0, mass_penalty=0), 1.)
    # This is why the note must not attribute the full adapter's answer uniquely
    # to pairs: the unary initializer has a single replacement route to optimum.
    close(score(('d', 'c')), .7)
    assert score(('p', 'c')) > score(('d', 'c'))
    report = dict(scope='Abstract score algebra only; not an implemented molecular algorithm or mutation campaign',
                  feasible_assignments=len(FEASIBLE), greedy_score=score(incumbent),
                  optimum=list(best()), optimum_score=score(best()),
                  edge_removed_optimum=score(best(edge=False), edge=False),
                  zero_penalty_optimum=score(best(kappa=0), kappa=0),
                  alternative_initializer_can_reach_optimum_by_single_reassignment=True,
                  molecular_data_loaded=False)
    (HERE/'design-check.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
