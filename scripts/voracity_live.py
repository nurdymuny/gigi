"""Fresh-process HTTP, auth, atomic-batch, and crash/restart checks."""
import argparse,base64,hashlib,hmac,json,os,socket,subprocess,tempfile,time,urllib.request,urllib.error
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
api='voracity-local-test-only';secret='voracity-local-namespace-test-only'
base=f'http://127.0.0.1:{port}'
receipts=[]
def call(path,data=None,auth=api,bearer=None):
    headers={'Content-Type':'application/json'}
    if auth:headers['X-API-Key']=auth
    if bearer:headers['Authorization']='Bearer '+bearer
    req=urllib.request.Request(base+path,data=None if data is None else json.dumps(data).encode(),headers=headers)
    start=time.perf_counter()
    try:
        with urllib.request.urlopen(req,timeout=60) as r:status,result=r.status,json.load(r)
    except urllib.error.HTTPError as e:status,result=e.code,json.load(e)
    receipts.append(dict(path=path,status=status,result=result,seconds=time.perf_counter()-start))
    return status,result
def token(ns):
    b64=lambda x:base64.urlsafe_b64encode(x).decode().rstrip('=')
    payload=b64(json.dumps(dict(email='test@example.invalid',ns=ns,owner=False,exp=int(time.time())+600)).encode())
    return payload+'.'+b64(hmac.new(secret.encode(),payload.encode(),hashlib.sha256).digest())
with tempfile.TemporaryDirectory(prefix='voracity-live-') as td:
    env=dict(os.environ,GIGI_DATA_DIR=td,PORT=str(port),GIGI_API_KEY=api,GIGI_JWT_SECRET=secret)
    env.pop('GIGI_APP_BUNDLES',None);env.pop('TIGRIS_BUCKET_NAME',None)
    process=None
    def start(number):
        global process
        log=(a.output/f'engine-{number}.log').open('w')
        process=subprocess.Popen([str(a.binary.resolve())],env=env,stdout=log,stderr=log);log.close()
        deadline=time.time()+60
        while time.time()<deadline:
            if process.poll() is not None:raise RuntimeError('engine exited; inspect log')
            try:
                if call('/v1/health')[0]==200 and call('/v1/voracity')[0]==200:return
            except (OSError,TimeoutError):pass
            time.sleep(.1)
        raise RuntimeError('engine readiness timeout')
    try:
        start(1)
        assert call('/v1/voracity',auth=None)[0]==401
        fixture=json.loads((Path(__file__).resolve().parents[1]/'tests/fixtures/voracity/reference.json').read_text())['cases'][0]
        status,f=call('/v1/voracity/prepare',dict(dictionary=fixture['dictionary']));assert status==200
        status,b=call('/v1/voracity/project',dict(frame=f['frame'],observations=[fixture['observation']]*3,noise_bounds=[fixture['noise']]*3));assert status==200
        query=dict(frame=f['frame'],batch=b['batch'],budget=fixture['budget'])
        status,before=call('/v1/voracity/query',query);assert status==200
        assert all(r['support']==fixture['expected']['v2']['support'] for r in before['results'])
        files_before=sorted((Path(td)/'voracity-v1').glob('*.json'))
        assert call('/v1/voracity/project',dict(frame=f['frame'],observations=[fixture['observation'],[1.,2.]]))[0]==422
        assert sorted((Path(td)/'voracity-v1').glob('*.json'))==files_before
        assert call('/v1/voracity/query',dict(query,typo=True))[0]==422
        assert call('/v1/voracity/query',query,auth=None,bearer=token('ns_abcdef123456'))[0]==422
        # A separate tenant can create/query its own frame, but cannot read ours.
        tenant=token('ns_abcdef123456')
        st,tf=call('/v1/voracity/prepare',dict(dictionary=fixture['dictionary']),auth=None,bearer=tenant);assert st==200
        st,tb=call('/v1/voracity/project',dict(frame=tf['frame'],observations=[fixture['observation']]),auth=None,bearer=tenant);assert st==200
        assert call('/v1/voracity/query',dict(frame=tf['frame'],batch=tb['batch'],budget=fixture['budget']),auth=None,bearer=tenant)[0]==200
        process.kill();process.wait(timeout=20);start(2)
        status,after=call('/v1/voracity/query',query);assert status==200 and before==after
        detailed=call('/v1/voracity/query',dict(query,detail=True))[1]
        assert len(detailed['results'][0]['prediction'])==len(fixture['observation'])
        assert 'prediction' not in after['results'][0]
    finally:
        if process and process.poll() is None:process.kill();process.wait(timeout=20)
summary={'fresh_binary_sha256':hashlib.sha256(a.binary.read_bytes()).hexdigest(),'restart_after_kill_exact':True,'failed_batch_left_no_partial_object':True,'auth_and_namespace_gates':True,'requests':len(receipts)}
(a.output/'receipts.json').write_text(json.dumps({'summary':summary,'receipts':receipts},indent=2)+'\n');print(json.dumps(summary,indent=2))
