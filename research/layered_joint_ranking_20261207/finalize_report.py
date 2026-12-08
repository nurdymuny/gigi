"""Publish aggregate receipts from the completed, independently audited run.

This does not fit, tune, read fresh data, or publish candidate identities.
"""
from pathlib import Path
import json
import shutil
from bank import read, require, sha, write

HERE = Path(__file__).resolve().parent
BANK = HERE / 'local-work/full-v4'
RANK = HERE / 'local-work/ranking-v4'
PILOT = HERE / 'local-work/pilot-v4'


def main():
    census = read(BANK / 'census.json')
    results = read(RANK / 'results.json')
    joint_audit = read(BANK / 'independent-audit.json')
    rank_audit = read(RANK / 'audit.json')
    opt = read(HERE / 'optimization-summary.json')
    require(joint_audit['pass_all'] and rank_audit['pass_all'], 'independent audits required')
    require(census['queries'] == results['molecules'] == 1280, 'full cohort required')
    require(joint_audit['bank_census_sha256'] == sha(BANK / 'census.json'), 'bank audit is stale')
    require(rank_audit['results_sha256'] == sha(RANK / 'results.json'), 'ranking audit is stale')
    require(opt['bank_census_sha256'] == sha(BANK / 'census.json'), 'optimizer summary is stale')
    evidence = HERE / 'evidence'
    evidence.mkdir(exist_ok=True)
    copied = {}
    for source, name in (
        (RANK / 'results.json', 'ranking-results.json'),
        (RANK / 'audit.json', 'ranking-audit.json'),
        (RANK / 'ranking-freeze.json', 'ranking-freeze.json'),
        (RANK / 'common-parity.json', 'common-parity.json'),
        (BANK / 'feature-freeze.json', 'feature-freeze.json'),
        (PILOT / 'feature-freeze.json', 'pilot-feature-freeze.json'),
        (HERE / 'optimization-summary.json', 'optimization-summary.json'),
        (HERE / 'audit-replay-regression.json', 'audit-replay-regression.json'),
    ):
        shutil.copyfile(source, evidence / name)
        copied[name] = sha(source)
    # Keep identities, raw assignments and candidate labels in ignored local-work.
    for source, name, omitted in (
        (BANK / 'census.json', 'bank-summary.json', {'records'}),
        (PILOT / 'census.json', 'pilot-summary.json', {'records'}),
        (BANK / 'independent-audit.json', 'joint-audit.json', {'selection', 'checks'}),
        (PILOT / 'independent-audit.json', 'pilot-audit.json', {'selection', 'checks'}),
    ):
        value = read(source)
        write(evidence / name, {k: v for k, v in value.items() if k not in omitted})
        copied[name] = dict(aggregate_sha256=sha(evidence / name), original_sha256=sha(source))
    controls = {}
    for name in ('joint', 'search', 'bank', 'certificate', 'refusal', 'rank'):
        receipt = read(HERE / (name + '-controls.json'))
        require(receipt['baseline_pass'] and receipt['restored_pass'], 'control baseline failed')
        require(all(m['killed'] for m in receipt['mutants'].values()), 'surviving source mutation')
        controls[name] = dict(tests=receipt['test_count'], mutations=len(receipt['mutants']),
                              sha256=sha(HERE / (name + '-controls.json')))
    write(evidence / 'manifest.json', dict(
        kind='aggregate-only completed layered ranking receipts', copied=copied, controls=controls,
        full_test_suite_sha256=sha(HERE / 'final-test-suite.txt'),
        environment_sha256=sha(HERE / 'environment.json'),
        report_script_sha256=sha(Path(__file__)), holdout_sealed=True, no_submission=True))

    labels = [('baseline', 'Frozen B0'), ('common_rich', 'Common rich baseline'),
              ('greedy_joint', 'Joint greedy'), ('voracity_joint', 'Joint Voracity'),
              ('milp_joint', 'Joint MILP'), ('separable', 'Separable control'),
              ('unlinked', 'All relationships removed')]
    lines = ['# Full layered fingerprint ranking: executed results', '',
             '7 December 2026. These are five-fold results on the same 1,280 previously opened '
             'development molecules, not a fresh holdout or Kaggle submission.', '',
             '| Pipeline | MRR@25 | Top-1 molecules |', '|---|---:|---:|']
    lines += [f"| {label} | {results['mrr'][name]:.9f} | {results['top1'][name]} / 1280 |"
              for name, label in labels]
    lines += ['', '## Predeclared comparisons', '',
              '| Voracity compared with | Mean MRR difference | Paired descriptive 95% interval |',
              '|---|---:|---:|']
    for name, label in [('common_rich', 'Common rich baseline (primary)'), ('greedy_joint', 'Joint greedy'),
                        ('milp_joint', 'Joint MILP'), ('separable', 'Separable control'), ('unlinked', 'All relationships removed')]:
        entry = results['comparisons']['voracity_joint_minus_' + name]
        # The paired estimator is the difference of full-cohort means.
        delta = results['mrr']['voracity_joint'] - results['mrr'][name]
        lo, hi = entry['interval']
        lines.append(f'| {label} | {delta:+.9f} | [{lo:+.9f}, {hi:+.9f}] |')
    lines += ['', '![Paired Voracity comparisons](ranking-comparisons.png)', '',
              f"- Representation gate: **{'passed' if results['representation_gate'] else 'not passed'}**.",
              f"- Relationship attribution gate: **{'passed' if results['relationship_gate'] else 'not passed'}**.",
              f"- Voracity search advantage gate: **{'passed' if results['search_advantage_gate'] else 'not passed'}**.", '',
              'The intervals use 2,000 paired molecule bootstrap samples with the frozen seed. '
              'They are conditional on fitted models and do not undo repeated use of this development cohort.', '',
              '## What reached ranking', '',
              f"All {census['graphs_checked']:,} cached spectrum-candidate graph cells and all "
              f"{rank_audit['candidate_entries']:,} candidate entries were retained and checked. "
              f"{census['eligible_queries']} queries had compatible measured spectrum pairs; "
              f"{census['joint_available_queries']} had every candidate certified and therefore an active added joint score.", '',
              f"There were {census['attempted']:,} attempted candidate problems, {census['certified']:,} certified, "
              f"and {census['unresolved']} unresolved. Of the unresolved cases, {census['numerical_refusals']} "
              'were explicit numerical refusals. After the first unresolved candidate, remaining new solves '
              'in that query were skipped, but its candidates and original graph checks were retained.', '',
              'The added scalar is zero for every candidate and method in an unavailable query. '
              'Common rich features remain; their coefficients are refitted, so this is not an exact '
              'common-prediction fallback. The 340 queries without original graph evidence retain exact B0.', '',
              '## Search versus ranking', '']
    counts = opt['counts']; used = opt['ranking_available_only']
    lines += [f"Across certified attempted candidate problems, Voracity improved the joint objective over "
              f"greedy in {counts['voracity_better_greedy']:,} / {counts['certified']:,}. "
              f"Within the queries whose added score actually reached ranking, it improved "
              f"{used['voracity_better_greedy']:,} / {used['candidate_entries']:,} candidate assignments, "
              f"spread across {used['queries_with_search_difference']} queries.", '',
              f"In that ranking-available subset, greedy matched the numerical MILP optimum in "
              f"{used['greedy_at_milp']:,} candidate problems; Voracity did so in {used['voracity_at_milp']:,}. "
              'Agreement uses the declared 1e-8 objective tolerance. Better assignment objectives are '
              'not automatically better molecule ranks.', '',
              'The cross-spectrum relationships enter the full node decision problem before scalar readout. '
              'The new channel never uses the old 14 summaries. It nevertheless remains one fixed joint-energy '
              'feature appended to the common 38 features, rather than a learned tensor representation.', '',
              '## Verification and limits', '',
              f"The combined suite passed {sum(v['tests'] for v in controls.values())} tests. "
              f"All {sum(v['mutations'] for v in controls.values())} isolated source mutations were caught, "
              'including removal of relationships, pair moves, shared masking, rank input, and certificate safeguards. '
              'These controls prove the mechanisms are exercised; they do not prove a real-data benefit.', '',
              f"The independent joint auditor scanned every saved candidate receipt and replayed "
              f"{joint_audit['assignment_scores_independently_replayed']} assignments on the unchanged label-blind sample. "
              f"Maximum score discrepancy was {joint_audit['maximum_absolute_error']:.3g}. "
              f"The ranking auditor replayed {rank_audit['score_vectors_replayed']} score vectors, "
              f"verified {rank_audit['inner_choices_verified']} inner choices and recomputed "
              f"{rank_audit['paired_intervals_recomputed']} paired comparisons. The common rich baseline's "
              'choices and reciprocal ranks matched all five archived folds exactly.', '',
              'Byte-exact ranking replay requires the declared two-thread BLAS setup before '
              'NumPy initialization. The original auditor loaded NumPy first and used 16 threads, '
              'producing differences up to 3.55e-15 with no reciprocal-rank changes. Corrected '
              'startup restores exact replay without refitting or relaxing a tolerance. '
              'The preserved old auditor still fails; see '
              '[the replay regression receipt](evidence/audit-replay-regression.json).', '',
              'The fixed persistence/energy couplings are modeling assumptions, not measured ion trajectories. '
              'Collision energy is not time. The same evidence and objective are supplied to all searches. '
              'Greedy and Voracity share a 100,000-trial cap; MILP uses a separate 2-second cooperative '
              'solve budget and 100,000-node cap. These are not equal CPU budgets or a speed benchmark.', '',
              'Pre-ranking certificate contradictions, the analytic tie correction and their controls are documented '
              'in [CERTIFICATION_INCIDENT.md](CERTIFICATION_INCIDENT.md). No acceptance tolerance was relaxed. '
              'Numerical certificates are not exact-arithmetic proofs.', '',
              'The fresh holdout remains sealed. No Kaggle notebook or submission was changed. '
              'See [README.md](README.md) for the method and exact replay commands, and '
              '[evidence/manifest.json](evidence/manifest.json) for aggregate receipts and hashes.', '']
    (HERE / 'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    primary = results['comparisons']['voracity_joint_minus_common_rich']
    search = results['comparisons']['voracity_joint_minus_greedy_joint']
    delta_primary = results['mrr']['voracity_joint'] - results['mrr']['common_rich']
    delta_search = results['mrr']['voracity_joint'] - results['mrr']['greedy_joint']
    summary_lines = [
        '**Status: full v4 execution and both independent audits complete.**', '',
        '## Executed development result', '',
        'These scores cover all 1,280 previously opened development molecules. '
        'They are not fresh-holdout or Kaggle results.', '',
        '| Pipeline | Development MRR@25 | Top-1 molecules |', '|---|---:|---:|']
    summary_lines += [f"| {label} | {results['mrr'][name]:.9f} | {results['top1'][name]} / 1280 |"
                      for name, label in labels]
    summary_lines += ['',
        f"Voracity minus the common rich baseline: **{delta_primary:+.6f}**, "
        f"paired descriptive 95% interval [{primary['interval'][0]:+.6f}, {primary['interval'][1]:+.6f}]. "
        f"It improves the scored reciprocal rank for {primary['better']} queries, worsens it for {primary['worse']}, "
        f"and leaves that metric unchanged for {primary['equal']}.", '',
        f"Voracity minus greedy under identical joint evidence: **{delta_search:+.6f}**, "
        f"interval [{search['interval'][0]:+.6f}, {search['interval'][1]:+.6f}]. "
        f"Representation gate: **{'passed' if results['representation_gate'] else 'not passed'}**; "
        f"relationship-attribution gate: **{'passed' if results['relationship_gate'] else 'not passed'}**; "
        f"search-advantage gate: **{'passed' if results['search_advantage_gate'] else 'not passed'}**.", '',
        f"The added score was available for **{census['joint_available_queries']} / 1,280** queries "
        f"({census['joint_available_queries']} / {census['eligible_queries']} with compatible pairs). "
        f"There were {census['numerical_refusals']} numerical refusals and "
        f"{census['unresolved'] - census['numerical_refusals']} other unresolved candidate problems. "
        'Every query and candidate remains in the headline evaluation.', '',
        f"On ranking-available queries, Voracity improved {used['voracity_better_greedy']:,} "
        f"of {used['candidate_entries']:,} candidate assignments over greedy, across "
        f"{used['queries_with_search_difference']} queries. Assignment improvement and ranking "
        'improvement are reported separately.', '',
        'See [RESULTS.md](RESULTS.md) for all comparisons, coverage and interpretation; '
        '[evidence/manifest.json](evidence/manifest.json) for audit receipts; and '
        '[optimization-summary.json](optimization-summary.json) for objective gaps, '
        'moves, work counts and timings. The [comparison figure](ranking-comparisons.svg) '
        'is also available as [PDF](ranking-comparisons.pdf).', '',
        'This tests a fixed structured score derived from the full explanation layers. '
        'It does not establish whether another geometric encoding or a learned paired '
        'representation would distinguish molecules better.', '',
    ]
    readme = (HERE / 'README.md').read_text(encoding='utf-8')
    begin = readme.index('**Status:')
    end = readme.index('The preceding [14-summary experiment]')
    readme = readme[:begin] + '\n'.join(summary_lines) + '\n' + readme[end:]
    readme = readme.replace('Their completed v4 counts\nand outputs belong in the results section above.',
                            'Their completed v4 counts\nand outputs are linked in the results section above.')
    require('PENDING' not in readme, 'unfinished README placeholders')
    (HERE / 'README.md').write_text(readme, encoding='utf-8')
    print(json.dumps(dict(report=str(HERE / 'RESULTS.md'), tests=sum(v['tests'] for v in controls.values()),
                          mutations=sum(v['mutations'] for v in controls.values())), indent=2))


if __name__ == '__main__':
    main()
