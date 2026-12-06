"""Build a fresh stream binary, own an isolated server, and verify real HTTP.

No external Python packages. Closed forms + independent small-step RK4 are the
numerical oracle. The process/data directory belong only to this probe. Existing
engines and databases are untouched. Receipts contain no API keys.
"""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()


def close(actual, expected, tolerance=2e-9):
    assert math.isfinite(actual) and abs(actual-expected) <= tolerance*max(1,abs(expected)), (actual,expected)


def rk4(request):
    """Independent reference restricted to this fixture's mg-P/hour units.

    Augments the ordinary differential equations with integrated export; no
    matrix exponential, production scaling, or production stepping is reused.
    Step <= 1e-4 h. Each requested clock and every phase boundary is hit exactly.
    """
    assert request['time_unit']=='h'
    n=len(request['initial_state'])
    x=request['initial_state'][:]+[0.0]
    rows=[x[:]]
    t=0.0
    end=0.0
    cursor=1
    for p in request['phases']:
        end+=p['duration']
        def rhs(x):
            return [sum(p['a'][i][j]*x[j] for j in range(n))+sum(a*b for a,b in zip(p['b'][i],p['inputs']))+p['source'][i] for i in range(n)]+[sum(a*b for a,b in zip(p['export_rates'],x))]
        while t<end:
            target=min(end,request['observation_times'][cursor])
            steps=max(1,math.ceil((target-t)/1e-4))
            h=(target-t)/steps
            for _ in range(steps):
                k1=rhs(x)
                k2=rhs([a+h*b/2 for a,b in zip(x,k1)])
                k3=rhs([a+h*b/2 for a,b in zip(x,k2)])
                k4=rhs([a+h*b for a,b in zip(x,k3)])
                x=[a+h*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(x,k1,k2,k3,k4)]
            t=target
            if t==request['observation_times'][cursor]:
                rows.append(x[:])
                cursor+=1
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=True)
    target=Path(os.environ.get('CARGO_TARGET_DIR',ROOT/'target')).resolve()
    env=dict(os.environ,CARGO_TARGET_DIR=str(target),CARGO_BUILD_JOBS='2',CARGO_PROFILE_DEV_DEBUG='0')
    binary=target/'debug'/('gigi-stream.exe' if os.name=='nt' else 'gigi-stream')
    with (out/'build.log').open('w',encoding='utf-8') as log:
        subprocess.run(['cargo','build','--locked','--bin','gigi-stream'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1200)
    source_hashes={p:sha(ROOT/p) for p in ['src/response.rs','src/bin/response_handlers/mod.rs','src/bin/gigi_stream.rs','openapi.json','Cargo.lock','scripts/verify_response_live.py','examples/physics/forced_response.json','examples/physics/response_trace.json']}
    report={'binary_sha256':sha(binary),'binary_mtime_ns':binary.stat().st_mtime_ns,'build':'cargo build --locked --bin gigi-stream; fresh owned process; default features','source_hashes':source_hashes,'checks':[]}
    forced=json.loads((ROOT/'examples/physics/forced_response.json').read_text())
    trace=json.loads((ROOT/'examples/physics/response_trace.json').read_text())
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    base=f'http://127.0.0.1:{port}'
    key=secrets.token_hex(24)
    # Remove deployment configuration before starting a disposable local engine.
    env={k:v for k,v in env.items() if not k.startswith(('TIGRIS_','GIGI_')) and k not in ['PORT','AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY','AWS_ENDPOINT_URL']}
    receipts=[]
    def call(path,body=None,auth=True):
        headers={'Content-Type':'application/json'}
        if auth: headers['X-API-Key']=key
        req=Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
        try:
            with urlopen(req,timeout=30) as r: status,data=r.status,json.load(r)
        except HTTPError as e: status,data=e.code,json.load(e)
        receipts.append({'path':path,'authenticated':auth,'request':body,'status':status,'response':data})
        return status,data
    def passed(name):
        report['checks'].append(name)
        print('PASS '+name,flush=True)
    with tempfile.TemporaryDirectory(prefix='gigi-response-live-') as directory:
        env.update(PORT=str(port),GIGI_API_KEY=key,GIGI_DATA_DIR=directory)
        with (out/'server.log').open('w',encoding='utf-8') as log:
            process=subprocess.Popen([str(binary)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
            try:
                deadline=time.monotonic()+60
                while True:
                    if process.poll() is not None: raise RuntimeError('owned server exited; inspect server.log')
                    try:
                        with urlopen(base+'/v1/health',timeout=1) as r:
                            if r.status==200: break
                    except (URLError,TimeoutError): pass
                    if time.monotonic()>deadline: raise TimeoutError('owned server not ready')
                    time.sleep(.2)
                status,_=call('/v1/physics/forced-response',forced,auth=False)
                assert status==401
                passed('new endpoints retain normal authentication')
                status,catalog=call('/v1/physics')
                assert status==200 and len(catalog['endpoints'])==2
                status,api=call('/v1/openapi.json')
                assert status==200
                for path in ['/v1/physics','/v1/physics/forced-response','/v1/physics/response-trace']: assert path in api['paths']
                passed('native routes appear in live discovery and OpenAPI')
                status,result=call('/v1/physics/forced-response',forced)
                assert status==200 and len(result['samples'])==len(forced['observation_times'])
                oracle=rk4(forced)
                for sample,reference,t in zip(result['samples'],oracle,forced['observation_times']):
                    assert sample['time']==t
                    for a,b in zip(sample['state'],reference): close(a,b)
                    close(sample['ledger']['exported_mg_p'],reference[-1])
                    close(sample['output'][0],2*reference[0])
                    close(sample['ledger']['balance_residual_mg_p'],0)
                close(result['ledger']['input_mg_p'],2)
                close(result['ledger']['initial_mg_p'],1)
                passed('coupled forced phases match independent RK4 at every real observation time')
                cascade=copy.deepcopy(forced)
                cascade['phases']=cascade['phases'][:1]
                cascade['phases'][0]['duration']=2
                cascade['phases'][0]['inputs']=[0]
                cascade['observation_times']=[0,math.log(2),2]
                status,result=call('/v1/physics/forced-response',cascade)
                assert status==200
                close(result['samples'][1]['output'][0],.5)
                close(result['ledger']['exported_mg_p'],(1-math.exp(-2))**2)
                passed('closed-form outlet pulse and cumulative export')
                singular=copy.deepcopy(cascade)
                p=singular['phases'][0]
                p['a']=[[0,0],[0,0]]; p['export_rates']=[0,0]; p['inputs']=[2]; p['source']=[.5,0]
                status,result=call('/v1/physics/forced-response',singular)
                assert status==200
                close(result['ledger']['remaining_mg_p'],6)
                close(result['ledger']['input_mg_p'],5)
                passed('singular generator integrates forcing without an inverse')
                for name,edit,reason in [
                    ('missing export',lambda q:q['phases'][0].update(export_rates=[0,0]),'column'),
                    ('wrong allocation',lambda q:q['phases'][0].update(b=[[2],[0]]),'input column'),
                    ('duplicate clock',lambda q:q.update(observation_times=[0,1,1,2]),'strictly increasing'),
                    ('unknown key',lambda q:q['phases'][0].update(exportRates=[2,0]),'unknown field')]:
                    bad=copy.deepcopy(forced); edit(bad)
                    status,result=call('/v1/physics/forced-response',bad)
                    assert status==422 and reason in result['error'],(name,status,result)
                    passed('actionable refusal: '+name)
                status,result=call('/v1/physics/response-trace',trace)
                assert status==200
                close(result['left']['exported_mg_p'],1)
                close(result['right']['exported_mg_p'],3)
                close(result['left']['mean_arrival_seconds'],1)
                close(result['right']['mean_arrival_seconds'],3)
                passed('same shape with different timing preserves unequal physical export')
                ramp=copy.deepcopy(trace)
                for side in ['left','right']:
                    ramp[side].update(times=[0,.3,1],concentration=[0,.3,1],flow=[0,.3,1])
                ramp.update(window_seconds=[0,1],max_gap_seconds=1)
                status,result=call('/v1/physics/response-trace',ramp)
                assert status==200
                close(result['left']['exported_mg_p'],1/3)
                close(result['left']['mean_arrival_seconds'],.75)
                passed('quadratic concentration-times-flow integral, not endpoint trapezoids')
                for name,edit,reason in [
                    ('gap',lambda q:q.update(max_gap_seconds=1),'gap'),
                    ('extrapolation',lambda q:q.update(window_seconds=[0,7]),'cover'),
                    ('missing flow',lambda q:q['left'].pop('flow'),'missing field'),
                    ('clock origin',lambda q:q['right'].update(clock_origin='other'),'clock_origin')]:
                    bad=copy.deepcopy(trace); edit(bad)
                    status,result=call('/v1/physics/response-trace',bad)
                    assert status==422 and reason in result['error'],(name,status,result)
                    passed('trace refuses '+name)
                report['passed']=len(report['checks'])
            finally:
                process.terminate()
                try: process.wait(timeout=10)
                except subprocess.TimeoutExpired: process.kill(); process.wait(timeout=10)
                (out/'http_receipts.json').write_text(json.dumps(receipts,indent=2)+'\n',encoding='utf-8')
                (out/'results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'{report["passed"]} live checks passed; owned server stopped.',flush=True)


if __name__=='__main__':
    main()
