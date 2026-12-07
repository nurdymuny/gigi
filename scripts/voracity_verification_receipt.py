"""Summarize completed operator runs; the process exit must be supplied explicitly."""
import argparse,json,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--full-suite-exit',type=int,required=True);a=p.parse_args()
assert a.full_suite_exit==0,'a failed or still-running suite is not a pass'
root=Path(__file__).resolve().parents[2]
def read(name):return json.loads((root/name).read_text())
log=(root/'all-targets-release.log').read_text()
runs=re.findall(r'test result: (\w+)\. (\d+) passed; (\d+) failed; (\d+) ignored',log)
assert runs and all(r[0]=='ok' and r[2]=='0' for r in runs)
mutations=read('mutations-final/summary.json')['records']+read('mutation-output-shape/summary.json')['records']
bad=[r for r in mutations if r['name'] not in ['baseline','restored']]
assert len(bad)==14 and len({r['name'] for r in bad})==14
assert all(r['compiled'] and r['assertion_failure'] and r['exit']!=0 for r in bad)
assert all(r['exit']==0 for r in mutations if r['name'] in ['baseline','restored'])
result=dict(production_code_commit='56acda19474a5776a843637e54e0969ce3c6ea3e',test_and_diagnostic_commit='bd4d33737e33a29db92518f4d85993830e816755',
 full_release_command=['cargo','test','--locked','--release','--all-targets','--features','kahler imagine sharded transactions patterns causal_states wish halcyon post_kahler_phase1','--','--test-threads=1'],
 full_release_exit=a.full_suite_exit,test_binaries=len(runs),passed=sum(int(x[1]) for x in runs),failed=sum(int(x[2]) for x in runs),preexisting_ignored=sum(int(x[3]) for x in runs),
 debug_run='Stopped after complete release suite passed; partial log retained.',mutation_controls=len(bad),all_designated_mutations_assertion_failed=True,baseline_and_restored_suites_passed=True,
 speed=read('benchmark-final/results.json')['summary'],live=read('live-final/receipts.json')['summary'])
(root/'verification-public.json').write_text(json.dumps(result,indent=2)+'\n')
print('Saved verified summary:',result['passed'],'tests and',len(bad),'removal controls')
