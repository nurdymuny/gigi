"""Frozen-cohort numerical parity and paired native speed comparison.

Primary speed gate: median updated/refactor query ratio < 1, paired bootstrap
95% upper bound < 1, and p95 ratio <= 1.05. No relaxation of numerical gates.
HTTP and Python comparisons are reported separately, never mixed with kernels.
"""
import argparse,hashlib,json,os,subprocess,tempfile,time
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--bio-repo',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
import sys
sys.path.insert(0,str(a.bio_repo))
from experiments.voracity_dual.algorithm import PreparedDictionary,query
fixtures=json.loads((ROOT/'tests/fixtures/voracity/reference.json').read_text())
rng=np.random.default_rng(628431)
records=[]
with tempfile.TemporaryDirectory(prefix='voracity-bench-') as td:
    proc=subprocess.Popen([str(a.binary.resolve()),td],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    def call(action,request,repeat=1):
        proc.stdin.write(json.dumps(dict(action=action,request=request,repeat=repeat))+'\n');proc.stdin.flush()
        response=json.loads(proc.stdout.readline());assert 'error' not in response,response
        return response
    try:
        for case in fixtures['cases']:
            f=call('prepare',{'dictionary':case['dictionary']})
            frame=f['result']['frame'];b=call('project',dict(frame=frame,observations=[case['observation']],noise_bounds=[case['noise']]))
            request=dict(frame=frame,batch=b['result']['batch'],budget=case['budget'])
            times={'updated':[],'refactor':[]};results={}
            for round in range(5):
                for kernel in rng.permutation(['updated','refactor']):
                    r=call('query',dict(request,kernel=str(kernel)),repeat=10)
                    results[kernel]=r['result']['results'][0];times[kernel].extend(r['seconds'])
            expected=case['expected']['v2']
            for result in results.values():
                assert result['support']==expected['support'],case['name']
                assert result['backward_status']==expected['backward_status']
                np.testing.assert_allclose(result['loss'],expected['loss'],rtol=1e-8,atol=1e-10)
                np.testing.assert_allclose(result['coefficients'],expected['coefficients'],rtol=1e-7,atol=1e-9)
            prepared=PreparedDictionary.prepare(np.array(case['dictionary']));obs=prepared.project(np.array(case['observation']),case['noise'])
            python_times=[]
            for _ in range(5):
                start=time.perf_counter();py=query(prepared,obs,case['budget']);python_times.append(time.perf_counter()-start)
            assert list(py.fit.support)==results['updated']['support']
            records.append(dict(name=case['name'],kind=case['kind'],seconds=times,python_seconds=python_times,prepare_seconds=f['seconds'],project_seconds=b['seconds'],result=results['updated']))
        # Independent scaling workload, no recovery-success claim from these.
        scaling=[]
        for n,p in [(64,18),(1024,32),(4096,64)]:
            d=rng.normal(size=(n,p));d/=np.linalg.norm(d,axis=0)
            y=rng.normal(size=(min(32,524288//n),n))
            f=call('prepare',dict(dictionary=d.tolist()));fid=f['result']['frame']
            b=call('project',dict(frame=fid,observations=y.tolist()));bid=b['result']['batch']
            req=dict(frame=fid,batch=bid,budget=4)
            samples={}
            for mode in rng.permutation(['updated','refactor']):samples[str(mode)]=call('query',dict(req,kernel=str(mode)),repeat=5)
            for x,z in zip(samples['updated']['result']['results'],samples['refactor']['result']['results']):
                assert x['support']==z['support'];np.testing.assert_allclose(x['loss'],z['loss'],rtol=1e-9,atol=1e-9)
            detailed=call('query',dict(req,detail=True))
            singles=[]
            for i,obs in enumerate(y):
                one=call('project',dict(frame=fid,observations=[obs.tolist()]));singles+=one['seconds']
                actual=call('query',dict(frame=fid,batch=one['result']['batch'],budget=4))['result']['results'][0]
                assert actual['support']==samples['updated']['result']['results'][i]['support']
                np.testing.assert_allclose(actual['loss'],samples['updated']['result']['results'][i]['loss'],rtol=1e-10,atol=1e-9)
            scaling.append(dict(n=n,p=p,batch=len(y),seconds={k:v['seconds'] for k,v in samples.items()},prepare=f['seconds'],batch_project=b['seconds'],individual_project=singles,compact_bytes=len(json.dumps(samples['updated']['result']).encode()),detailed_bytes=len(json.dumps(detailed['result']).encode())))
    finally:proc.stdin.close();proc.wait(timeout=30)
archived=[r for r in records if r['kind']=='archived']
ratios=np.array([np.median(r['seconds']['updated'])/np.median(r['seconds']['refactor']) for r in archived])
bootstrap=[float(np.median(rng.choice(ratios,len(ratios),replace=True))) for _ in range(5000)]
summary={'cohort_count':len(archived),'development_count':len(records)-len(archived),'all_decisions_match':True,'median_updated_over_refactor':float(np.median(ratios)),'p95_updated_over_refactor':float(np.quantile(ratios,.95)),'paired_bootstrap_median_interval':np.quantile(bootstrap,[.025,.975]).tolist(),'median_updated_ms':float(np.median([np.median(r['seconds']['updated']) for r in archived])*1000),'median_refactor_ms':float(np.median([np.median(r['seconds']['refactor']) for r in archived])*1000),'median_python_ms':float(np.median([np.median(r['python_seconds']) for r in archived])*1000)}
summary['speed_gate']=summary['median_updated_over_refactor']<1 and summary['paired_bootstrap_median_interval'][1]<1 and summary['p95_updated_over_refactor']<=1.05
data={'summary':summary,'records':records,'scaling':scaling,'binary_sha256':hashlib.sha256(a.binary.read_bytes()).hexdigest(),'archive_sha256':fixtures['archive_sha256'],'source_sha256':{str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in [ROOT/'src/voracity.rs',ROOT/'src/voracity/solver.rs']}}
(a.output/'results.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(summary,indent=2));assert summary['speed_gate'],'speed gate failed; do not deploy'
