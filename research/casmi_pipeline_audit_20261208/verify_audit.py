"""Verify completed audit receipts against current source and frozen artifacts.

This is receipt/integrity verification, not a replacement for the recorded
numerical runs. It reads no new measurement arrays and fits no model.
"""
from pathlib import Path
import hashlib
import json
import re
import sys

HERE=Path(__file__).resolve().parent


def read(name):return json.loads((HERE/name).read_text(encoding='utf-8'))
def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def verify_sources(mapping,relative=False):
    for name,expected in mapping.items():
        path=HERE/name if relative else Path(name)
        if sha(path)!=expected:raise AssertionError('Receipt source differs: '+str(path))


def main():
    inventory=read('source-inventory.json')
    verify_sources(inventory['preserved_artifacts'])
    verify_sources({r['absolute_path']:r['sha256'] for r in inventory['records']})
    controls={}
    for filename,expected_tests,count,flag in (
        ('rebuild-contract-controls.json',19,15,'caught'),
        ('rebuild-pipeline-controls.json',6,5,'killed')):
        value=read(filename)
        verify_sources(value['sources'],True)
        assert value['baseline']['exit_code']==value['restored']['exit_code']==0
        assert value['tests']==expected_tests and len(value['mutants'])==count
        assert all(r[flag] for r in value['mutants'].values())
        controls[filename]={'tests':expected_tests,'source_mutants_killed':count}
    rebuilt=read('rebuilt-pipeline.json')
    verify_sources(rebuilt['source_and_input_sha256'])
    verify_sources(rebuilt['imported_source_sha256'])
    assert rebuilt['outer_score_hashes_exact']==rebuilt['outer_rr_exact']==30
    assert rebuilt['no_production_numeric_imports'] and rebuilt['holdout_sealed']
    assert rebuilt['funnel']['full_order_changed_queries']==393
    assert rebuilt['funnel']['truth_rank_changed_queries']==0
    inputs=read('rebuilt-inputs.json')
    assert inputs['source_sha256']==sha(HERE/'rebuild_inputs.py')
    graph=read('graph_receipt.json');assert graph['pass_all']
    verify_sources(graph['source_sha256'])
    assert len(graph['synthetic']['source_removal_controls'])==6
    assert all(v['killed'] for v in graph['synthetic']['source_removal_controls'].values())
    bridge=read('rebuilt-graph-bridge.json');assert bridge['pass_all']
    verify_sources(bridge['source_sha256'])
    for case in bridge['cases']:verify_sources(case['source_sha256'])
    assert bridge['planted_mechanism_controls']['receipt_sha256']==sha(HERE/'graph_receipt.json')
    ranking=read('ranking_summary.json')
    assert ranking['replay_score_hashes_exact']==120 and ranking['independent_refits']==30 and ranking['refit_rr_exact']
    injection=read('ranking_injection_controls.json')
    assert all(r['killed'] for r in injection['source_removal_controls'].values())
    cache=read('upstream_cache_contract_controls_v3.json')
    assert cache['source_sha256']==sha(HERE/'upstream_provenance_checks.py')
    assert cache['intact_pass'] and cache['guard_removed_gate_failed']
    assert len(cache['swaps'])==16 and all(x['swapped_value_refused'] for x in cache['swaps'])
    assert sha(HERE/'upstream_cache_binding_v2.json')=='fa14dc594847e5b6d70561e73ec1f4926367cd6972c95daed9a28a522136faf9'
    energy=read('upstream_energy_receipt.json')
    assert energy['failed_queries']==0 and energy['queries']==1280
    core=read('upstream_core_receipt.json');assert core['failures']==[]
    alignment=read('upstream_graph_alignment.json')
    assert alignment['queries']==1280 and alignment['graph_cells']==451872 and alignment['failed_queries']==0
    encoder=read('upstream_encoder_receipt.json')
    assert sum(x['views'] for x in encoder['canaries'])==64
    assert all(x['logits_exact'] and x['elements_exact'] for x in encoder['canaries'])
    identities=read('upstream_identity_receipt.json')
    assert identities['candidate_identity_checks']==165444
    assert identities['unique_admitted_candidate_pids']==124426
    assert identities['candidate_identity_mismatches']==identities['query_identity_mismatches']==identities['peak_digest_mismatches']==[]
    # Check every relative navigation link in the main report.
    linked=[]
    for target in re.findall(r'\]\(([^)]+)\)',(HERE/'README.md').read_text(encoding='utf-8')):
        if '://' in target or target.startswith('#'):continue
        path=HERE/target.split('#')[0]
        assert path.is_file(),target
        linked.append(target)
    report_files=sorted(p for p in HERE.iterdir() if p.is_file() and p.suffix in ('.py','.md','.json')
                        and p.name!='AUDIT_RECEIPT.json')
    result={'pass':True,'purpose':'integrity and completed-receipt verification; not new numerical evidence',
            'source_files_preserved':inventory['source_files'],'functions_catalogued':inventory['functions'],
            'frozen_artifacts_preserved':len(inventory['preserved_artifacts']),
            'rebuild_controls':controls,'graph_source_mutants_killed':6,
            'ranking_source_mutants_killed':len(injection['source_removal_controls']),
            'cache_swap_refusals':len(cache['swaps']),'cache_guard_removed_gate_failed':True,
            'independent_saved_score_hashes_exact':120,'independent_outer_refits':30,
            'clean_outer_hashes_exact':30,'clean_production_numeric_imports':False,
            'all_query_feature_reconstruction_failures':0,'graph_cell_identity_checks':451872,
            'encoder_views_reexecuted_exact':64,
            'candidate_chemical_identity_checks':165444,'unique_candidate_structures_canonicalized':124426,
            'opened_peak_digests_verified':identities['opened_peak_digest_checks'],
            'fresh_measurements_read':False,'main_report_links_checked':len(linked),
            'audit_artifact_sha256':{p.name:sha(p) for p in report_files}}
    (HERE/'AUDIT_RECEIPT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='audit_artifact_sha256'},indent=2))


if __name__=='__main__':main()
