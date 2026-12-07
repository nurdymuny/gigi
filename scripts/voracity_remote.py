"""Run an explicit operator action inside the existing Fly machine.

Authentication stays on the machine; no secret is read back or printed.
Output may contain private bundle names: save outside the public repository.
"""
import argparse,base64,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('action',choices=['census','snapshot','smoke','read-smoke']);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
common='''import json,os,urllib.request
def call(path,data=None):
    headers={"X-API-Key":os.environ["GIGI_API_KEY"],"Content-Type":"application/json"}
    req=urllib.request.Request("http://127.0.0.1:3142"+path,data=None if data is None else json.dumps(data).encode(),headers=headers)
    with urllib.request.urlopen(req,timeout=1200) as r:return json.load(r)
'''
scripts={
 'census':'''print(json.dumps({"health":call("/v1/health"),"bundles":call("/v1/bundles"),"ml":call("/v1/ml")}))''',
 'snapshot':'''print(json.dumps(call("/v1/admin/snapshot",{})))''',
 'smoke':'''import math
e=.12;s=math.sqrt(1+e*e)
f=call("/v1/voracity/prepare",{"dictionary":[[e/s,-e/s,.8,.8],[0,0,.6,0],[0,0,0,.6],[1/s,1/s,0,0],[0,0,0,0]]})
b=call("/v1/voracity/project",{"frame":f["frame"],"observations":[[1,0,0,0,.25],[1,0,0,0,0]]})
request={"frame":f["frame"],"batch":b["batch"],"budget":2}
r=call("/v1/voracity/query",request)
assert r["results"][0]["support"]==[0,1]
assert abs(r["results"][0]["loss"]-.0625)<1e-10
with open("/data/voracity-runtime-smoke.json","w") as h:json.dump({"request":request,"result":r},h)
print(json.dumps({"catalog":call("/v1/voracity"),"result":r,"health":call("/v1/health")}))''',
 'read-smoke':'''saved=json.load(open("/data/voracity-runtime-smoke.json"))
r=call("/v1/voracity/query",saved["request"])
assert r==saved["result"]
print(json.dumps({"restart_exact":True,"result":r,"health":call("/v1/health")}))'''
}
code=base64.b64encode((common+scripts[a.action]).encode()).decode()
command="python3 -c 'import base64;exec(base64.b64decode(\""+code+"\"))'"
proc=subprocess.run(['flyctl','ssh','console','--app','gigi-stream','-C',command],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
if proc.returncode:raise RuntimeError(proc.stderr)
result=json.loads(proc.stdout);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'action':a.action,'saved':str(a.output),'health':result.get('health'),'keys':list(result)}))
