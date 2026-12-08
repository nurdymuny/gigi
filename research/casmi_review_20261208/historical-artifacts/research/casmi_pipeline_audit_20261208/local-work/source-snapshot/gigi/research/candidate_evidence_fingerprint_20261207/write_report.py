"""Write a reviewable aggregate report from the completed, audited experiment."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    output = HERE / 'local-work/ranking-v1'
    result = read(output / 'results.json')
    audit = read(output / 'audit.json')
    bank = read(HERE / 'local-work/bank-v1/census.json')
    feature_audit = read(HERE / 'fingerprint-audit.json')
    assert audit['pass_all'] and feature_audit['pass_all']
    layered = read(HERE / 'layered-demo.json')
    layered_controls = read(HERE / 'layered-controls.json')
    assert layered['pass_all'] and layered_controls['baseline_pass'] and layered_controls['restored_pass']
    assert layered_controls['mutants'] and all(m['killed'] for m in layered_controls['mutants'].values())
    for name, digest in layered['source_files'].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
    assert hashlib.sha256((HERE / 'layered-controls.json').read_bytes()).hexdigest() == layered['controls_sha256']
    controls = {name: read(HERE / (name + '-controls.json')) for name in ('fingerprint','bank','ranking')}
    assert all(c['baseline_pass'] and c['restored_pass'] and all(m['killed'] for m in c['mutants'].values()) for c in controls.values())
    for filename in ('results.json', 'audit.json', 'rich-parity.json'):
        (HERE / filename).write_bytes((output / filename).read_bytes())
    bank_summary = {k:v for k,v in bank.items() if k != 'records'}
    (HERE / 'bank-summary.json').write_text(json.dumps(bank_summary, indent=2) + '\n', encoding='utf-8')
    rows = ['| Assignment method | Existing rich MRR@25 | With fingerprint | Change |',
            '|---|---:|---:|---:|']
    for method, label in [('greedy','Greedy'),('voracity','Voracity'),('milp','Certified MILP'),('no_edges','Parent links removed')]:
        old = result['mrr'][method + '_rich']; new = result['mrr'][method + '_fingerprint']
        rows.append(f'| {label} | {old:.6f} | {new:.6f} | {new-old:+.6f} |')

    def comparison(reference):
        c = result['comparisons']['voracity_fingerprint_minus_' + reference]
        lo, hi = c['interval']
        return f"{c['difference']:+.6f}, interval [{lo:+.6f}, {hi:+.6f}]; {c['better']} molecules better, {c['worse']} worse, {c['equal']} unchanged"

    representation = ('The predeclared representation gate passed.' if result['representation_gate'] else
                      'The predeclared representation gate did not pass; this run does not establish a ranking improvement from the new fingerprint.')
    relationship = ('The predeclared relationship-attribution gate passed on this opened development cohort.' if result['relationship_gate'] else
                    'The relationship-attribution gate did not pass. Synthetic mechanism checks cannot substitute for that real-data result.')
    search = ('The paired Voracity-versus-greedy interval is positive in this development run.' if result['search_advantage_gate'] else
              'The search comparison does not establish a Voracity advantage over greedy.')
    text = f'''# Candidate-specific evidence fingerprints

Bee Rosa Davis — 7 December 2026

This experiment preserves which fragments and parent–child hypotheses agree
across compatible measured spectra before reducing them to ranking features.
Greedy, Voracity and MILP receive the same candidate graphs and the same fitting
rules. The fingerprint is implemented and the complete opened-development
comparison has run. **{representation}**

{chr(10).join(rows)}

The unchanged strong B0 baseline is {result['mrr']['baseline']:.6f}. These scores
cover all 1,280 repeatedly opened development molecules; they are not Kaggle
scores or forecasts. The submitted B0 score remains 0.295. No new submission was
made, and the fresh holdout remains sealed.

## Primary result and attribution

The single predeclared primary comparison was Voracity with the fingerprint
versus its own existing rich representation:

- Against its own rich representation: {comparison('voracity_rich')}.
- Against the unchanged B0 baseline: {comparison('baseline')}.
- Against the strong MILP rich reference: {comparison('milp_rich')}.
- Against greedy with the same fingerprint: {comparison('greedy_fingerprint')}.
- Against parent links removed: {comparison('no_edges_fingerprint')}.
- Against cross-spectrum identity removed: {comparison('voracity_identity_removed')}.

{relationship} {search}

Intervals use 2,000 paired molecule bootstrap draws with seed 628431 and condition
on the fitted models. They do not account for the history of experiments on this
development cohort. The other methods and comparisons are reported without
choosing a new primary after viewing their outcomes. See [results.json](results.json).

The identity-deleted control removes all ten data-bearing new columns; its four
availability columns are constant within a query and cancel under candidate
centering. It is mathematically the own-rich representation plus zero columns.
Consequently it is a useful integration control, not an independent second
piece of statistical evidence. The parent-links-removed comparison still retains
fragment-identity overlap and uses its own optimized no-edges assignments.

## What was built

A fingerprint need not be a single vector. For one candidate the underlying
object can contain a spectrum-by-fragment matrix, a spectrum-by-parent-by-child
tensor (stored sparsely), and a matrix of comparable observations and measured
energy order. Decisions on peak assignments, relationships and consistency
across conditions can occupy different layers. Preserving those layers and
learning how to use them are separate tasks.

This frozen experiment tests 14 summaries of that object appended to the
existing 38 features. Its ranking head is still a linear listwise correction;
it does not perform multilayer inference on the full matrices. The graph traces
retain the underlying evidence. A negative result for these summaries is not a
test against every structured fingerprint or hierarchical decision model.
The new features are downstream of each spectrum's frozen assignment; evidence
from another spectrum cannot revise that assignment in this experiment. Cross-
spectrum constrained assignment would be a different search problem, requiring
the same joint graph and objective for greedy, Voracity and MILP.

[fingerprint.py](fingerprint.py) constructs selected-fragment, selected-root and
selected-edge maps for each candidate and spectrum. Fragment tokens come from
the frozen candidate enumeration; their numeric index is never a ranking
coordinate and is never compared between different molecules. Child weight is
split across distinct selected parent tokens so its edge contribution is not
counted repeatedly.

These tokens identify enumerated fragment hypotheses, including their cut
histories. The upstream `casmi/fragment_graph.py::enumerate_fragments` appends
components for each cut set without deduplicating identical atom sets across
histories. Distinct hypotheses for the same chemical piece can therefore split
cross-spectrum correspondence. The present result tests exact hypothesis
identity, not canonical chemical equivalence; merging aliases would also need
to preserve their distinct parent relationships.

Weighted overlap is the sum of the minimum shared-token weights. The 14 fixed
features contain six compatible-pair overlap means/SDs, four energy-oriented
overlap/co-occurrence means, and four availability fields. Two observations can
therefore have identical coverage totals while differing in whether they support
the same fragments or relationships. The original hypothesis graphs remain the
underlying evidence; this 14-column summary is not a lossless graph encoding.

Each fingerprint describes the solver's saved assignment. Consistent relabeling
of that assignment preserves the result, but different equal-score assignments
may support different relationships. This stage does not average over all
equally optimal explanations, and a MILP optimum does not certify a unique
chemical explanation.

Comparisons require fully known matching adduct, polarity, instrument and source.
Only distinct single measured collision energies supply an orientation. Mixed
energies are not averaged, and row order is not substituted for energy. The
energy descriptors depend on measured ordering, not the size of an energy gap.
They describe association, not kinetics or observed reaction trajectories.

Unknown measurements do not become negative evidence. An unavailable eligible
descriptor disables its entire block, with an explicit availability flag. It is
not dropped from a candidate-specific denominator. An unobserved parent peak is
not declared a chemical contradiction.

## Preserved multilayer representation, separately tested

The additional [layered.py](layered.py) API exposes the full supplied evidence
without forcing it into the 14-number summary. `build_layered` retains the peak
arrays, every explanation node, node-level parent links, assignments, objective
metadata and source provenance. `tensor_view` derives sparse spectrum-by-token
matrices and spectrum-by-parent-by-child tensors for each method. `comparability`
keeps condition applicability, graph availability and energy orientation separate.

The authoritative node tables retain alternatives that compete for the same
peak. Token aggregation alone cannot preserve those exclusivity constraints.
Allowed links and selected links remain distinct, and missing graph evidence
does not imply that a spectrum was never measured. The no-edges control has an
explicit cleared graph variant rather than silently reusing original links.

The structural demonstration exports only the first candidate of the already
frozen feature-audit sample: {layered['spectra']} spectra,
{layered['original_nodes']} explanation nodes, {layered['original_parent_links']}
parent links and {layered['token_count']} tokens. It exposes
{layered['spectra']} × {layered['token_count']} mass matrices and
{layered['spectra']} × {layered['token_count']} × {layered['token_count']}
relationship tensors in sparse coordinate form. The supplied measurements,
graphs and assignment records survive reconstruction and serialization.
This semantic roundtrip does not claim to recover discarded raw acquisition
data or preserve JSON byte formatting.

This API passed **{layered_controls['test_count']} tests** and
**{layered_controls['mutant_count']}/{layered_controls['mutant_count']} source-removal controls**,
including deletion of relationships, collapsing identities, confusing allowed
and selected links, and manufacturing measurement availability. An energy
averaging mutant exposed an initially vacuous toy control; the corrected fixture
and final intact/mutated/restored results are retained in
[layered-controls.json](layered-controls.json).

The structural API and [demonstration receipt](layered-demo.json) were added in
response to the multilayer clarification while the frozen ranking test ran.
They did not change its features or scores. **A decision model operating directly
on these layers has not been fitted or evaluated.** Matrix storage itself is not
evidence of learned geometry or improved ranking.

## Fairness and sealed data

The [protocol](PROTOCOL.md) was frozen before the new graph replay and ranking.
Its pre-build wording clarification about energy ordering is recorded explicitly.
The bank replays {bank['graphs_checked']:,} original graphs and checks
{bank['strict_certificates_checked']:,} stored strict MILP certificates. Original
assignment scores, graph hashes, row/candidate order, source provenance and work
budgets are checked. No new solver calls were made.
Greedy and Voracity retain the same 100,000-evaluation cap. MILP retains its
separate 60-second/100,000-node certification cap; solver nodes and heuristic
evaluations are different units. MILP is an optimal-assignment reference here,
not a claim of equal computation time.

The old bank has {bank['available_queries']} queries with common graph evidence;
{result['baseline_fallback_queries']} queries keep the exact B0 fallback.
There are {bank['pair_available_queries']} queries with compatible observation
pairs and {bank['energy_pair_available_queries']} with eligible energy pairs.
The same masks apply to all candidates and methods.

This experiment deliberately uses the original common-spectrum bank. It does
not simultaneously add the 220,896 potential cells from the compatibility study,
which would confound availability with representation. Original candidate lists,
including answer-absent queries, remain unchanged. The comparison includes every
candidate, not only an easy or answer-enriched shortlist.

The original five outer folds and inner validation splits are reused. Each of
eleven pipelines uses candidate centering, training-only scaling, the same
listwise fit and penalties 0.1/1/10 plus an explicit zero correction. Inner MRR
selects the penalty; zero wins ties, then stronger regularization. Zero returns
B0, so adding columns is not guaranteed to beat the own-rich comparator.

The existing rich-comparator choices and reciprocal ranks reproduced exactly in
all {audit['old_rich_fold_comparators_exact']} method/fold comparisons. No pretrained
encoder, source graph, original F3 file, SCJ component, native GIGI endpoint or
competition notebook was changed.

## Tests and independent audits

The combined synthetic suite passed **45 tests**. Actual isolated source
mutations killed **{sum(len(c['mutants']) for c in controls.values())}/30 mutants**:
13 fingerprint mechanisms, 9 bank guards and 8 ranking mechanisms. Intact and
restored suites passed. Initial test-first failures and mutation outputs are
preserved in the three control receipts.

The equal-coverage fixtures distinguish token correspondence from parent–child
relationships. Removing those mechanisms makes the intended assertions fail.
Other controls catch row-order energy substitution, unknown metadata pooling,
missing-pair dropping, unequal graph/budget inputs, broken certificates, training
leakage, lost fingerprint columns and missing baseline fallback. Relabeling graph
nodes, peaks or tokens consistently preserves the result.

An independent feature audit checks a preselected sample with a separately
written formula and scans all output arrays for range, mask and ablation
invariants. Its selection was frozen before its trace reads; see
[fingerprint-audit.json](fingerprint-audit.json).

The independent ranking audit replayed {audit['score_vectors_replayed']} saved
score vectors, checked {audit['inner_choices_verified']} inner selections,
reconstructed {audit['stationarity_checks']} numerical stationarity certificates,
and recomputed {audit['paired_intervals_recomputed']} paired comparisons. It uses
the earlier independent F3 audit implementation, not this runner's prediction
function. These are numerical optimization checks, not exact-arithmetic proofs.
See [audit.json](audit.json) and [test-suite.txt](test-suite.txt).

## Reproduce

Use the existing CASMI Python environment and the verified local F3 graph and
corrected energy banks. No fresh measurements are required. The scripts reject
changed frozen inputs; do not weaken guards to substitute a different dataset.
The prerequisite bank is documented in
[F3's README](../fragment_f3_20261207/README.md).

From this directory:

```powershell
$py = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $py -B -m unittest -v test_fingerprint test_bank test_ranking
& $py -B -m unittest -v test_layered
```

The original mutation receipts are hash-bound to the feature/ranking freezes.
For a fresh reproduction workspace, run `fingerprint_controls.py`,
`bank_controls.py` and `ranking_controls.py` before building a new bank. In this
completed workspace, retain the original receipts rather than overwriting them
with newly timed logs.

```powershell
& $py -B bank.py --output local-work/bank-v1 --workers 4
& $py -B ranking.py --bank local-work/bank-v1 --output local-work/ranking-v1 --run
& $py -B audit_results.py --bank local-work/bank-v1 --output local-work/ranking-v1
```

Existing matching checkpoints are verified and reused; changed freezes are
refused. Omitting `--run` from the ranking command freezes inputs without fitting.
The independent feature auditor has its own CLI, documented by `--help`.
`write_report.py` copies aggregate audited receipts and regenerates this README.
Per-query arrays, traces and model checkpoints remain in ignored local working
directories; this folder is not a standalone distribution of competition data.
The separate `export_layered_demo.py` reproduces the layered demonstration in a
fresh reproduction workspace and deliberately refuses to overwrite its saved
evidence. `layered_controls.py` runs its independent source-removal checks. The
full local example is under `local-work/layered-demo/`.

The implementation tests demonstrate that the intended mechanisms execute.
The development ranking results above determine whether those mechanisms helped
on these molecules. Neither claim substitutes for the other.
'''
    (HERE / 'README.md').write_text(text, encoding='utf-8')
    print('Wrote audited README and aggregate result receipts.')


if __name__ == '__main__':
    main()
