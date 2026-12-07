"""Separate native computation, native JSON encoding and local HTTP timings.

Diagnostic only: do not substitute these seeded scaling cases for the frozen
quality/speed gate. HTTP includes server parsing, authentication, scheduling,
computation, encoding and loopback transport; it is not internet latency.
"""
import argparse,hashlib,json,os,socket,subprocess,tempfile,time,urllib.request
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--engine',type=Path,required=True);p.add_argument('--probe',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
api='voracity-transport-local-only';base=f'http://127.0.0.1:{port}'
def http(action,request=None):
    data=None if request is None else json.dumps(request).encode()
    req=urllib.request.Request(base+action,data=data,headers={'X-API-Key':api,'Content-Type':'application/json'})
    start=time.perf_counter()
    with urllib.request.urlopen(req,timeout=60) as response:body=response.read()
    elapsed=time.perf_counter()-start;start=time.perf_counter();result=json.loads(body);decode=time.perf_counter()-start
    return dict(result=result,seconds=elapsed,client_decode_seconds=decode,bytes=len(body))
records=[]
with tempfile.TemporaryDirectory(prefix='voracity-transport-') as td:
    env=dict(os.environ,GIGI_DATA_DIR=td,PORT=str(port),GIGI_API_KEY=api)
    env.pop('GIGI_APP_BUNDLES',None);env.pop('TIGRIS_BUCKET_NAME',None)
    with (a.output/'engine.log').open('w') as log:
        engine=subprocess.Popen([str(a.engine.resolve())],env=env,stdout=log,stderr=log)
    probe=subprocess.Popen([str(a.probe.resolve()),td],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    def native(action,request,repeat=1):
        probe.stdin.write(json.dumps(dict(action=action,request=request,repeat=repeat))+'\n');probe.stdin.flush()
        result=json.loads(probe.stdout.readline());assert 'error' not in result,result;return result
    try:
        deadline=time.time()+60
        while True:
            if engine.poll() is not None:raise RuntimeError('engine exited')
            try:http('/v1/voracity');break
            except OSError:
                if time.time()>deadline:raise
                time.sleep(.1)
        rng=np.random.default_rng(901736)
        for n,p in [(64,18),(4096,64)]:
            d=rng.normal(size=(n,p));d/=np.linalg.norm(d,axis=0);y=rng.normal(size=(32,n))
            prep=http('/v1/voracity/prepare',dict(dictionary=d.tolist()))
            frame=prep['result']['frame'];project=http('/v1/voracity/project',dict(frame=frame,observations=y.tolist()))
            request=dict(frame=frame,batch=project['result']['batch'],budget=4)
            for detail in [False,True]:
                q=dict(request,detail=detail);warm=native('query',q);http('/v1/voracity/query',q)
                computed=native('query',q,repeat=10)
                encoded=native('serialize',computed['result'],repeat=20)
                wire=[http('/v1/voracity/query',q) for _ in range(10)]
                assert all(w['result']==computed['result'] for w in wire)
                assert all(w['bytes']==encoded['bytes'] for w in wire)
                assert all(('prediction' in r)==detail for r in computed['result']['results'])
                records.append(dict(n=n,p=p,batch=32,detail=detail,native_query_seconds=computed['seconds'],native_json_seconds=encoded['seconds'],http_seconds=[w['seconds'] for w in wire],client_decode_seconds=[w['client_decode_seconds'] for w in wire],wire_bytes=encoded['bytes'],prepare_http_seconds=prep['seconds'],project_http_seconds=project['seconds']))
    finally:
        probe.stdin.close();probe.wait(timeout=20)
        engine.kill();engine.wait(timeout=20)
result=dict(records=records,engine_sha256=hashlib.sha256(a.engine.read_bytes()).hexdigest(),probe_sha256=hashlib.sha256(a.probe.read_bytes()).hexdigest(),all_http_answers_match_native=True)
(a.output/'results.json').write_text(json.dumps(result,indent=2)+'\n')
for r in records:print(json.dumps({**{k:r[k] for k in ['n','p','detail','wire_bytes']},**{k:float(np.median(r[k]))*1000 for k in ['native_query_seconds','native_json_seconds','http_seconds','client_decode_seconds']}}))
