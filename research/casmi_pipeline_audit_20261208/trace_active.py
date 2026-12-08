"""Observe the old saved-head path; profiling is separate from reconstruction."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='2'
from pathlib import Path
import collections
from functools import lru_cache
import hashlib
import json
import runpy
import socket
import sys
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
GIGI=HERE.parents[1]
CASMI=GIGI.parent/'voracity-casmi26'
OLD=GIGI/'research/layered_joint_ranking_20261207'


def main():
    calls=collections.Counter();edges=collections.Counter()
    prefixes=tuple(str(p).lower() for p in (GIGI/'research',CASMI/'casmi',CASMI/'scripts'))
    @lru_cache(maxsize=None)
    def identity(code):return (str(Path(code.co_filename).resolve()),code.co_firstlineno,code.co_name)
    def profile(frame,event,arg):
        if event!='call' or not frame.f_code.co_filename.lower().startswith(prefixes):return
        target=identity(frame.f_code);calls[target]+=1
        caller=frame.f_back
        if caller and caller.f_code.co_filename.lower().startswith(prefixes):edges[(identity(caller.f_code),target)]+=1
    def refuse_network(*args,**kwargs):raise RuntimeError('Audit trace forbids network connections')
    sys.path.insert(0,str(OLD))
    sys.setprofile(profile)
    try:
        with patch.object(socket.socket,'connect',refuse_network),patch.object(socket.socket,'connect_ex',refuse_network):
            import rank
            data,base,matrices,available,fresh,inputs=rank.load_inputs(OLD/'local-work/full-v4')
            prior=rank.read(CASMI/'evidence/ranking-development-v2/fold-0.json')
            saved=rank.read(OLD/'local-work/ranking-v4/fold-0.json')
            index={g['key']:i for i,g in enumerate(data.groups)}
            train=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']]
            offset=rank.offsets(data,base,prior['outer_stage'],train,external)
            receipts=[]
            for method in rank.PIPELINES:
                model=saved['outer_models'][method]
                scores=rank.predict_saved(data,matrices[method],offset,external,available,model)
                digest=rank.score_digest(scores[data.rows(external)])
                rr=rank.evaluate_full_candidates(data,scores,external)
                if digest!=model['candidate_scores_sha256'] or rr!=model['rr']:
                    raise RuntimeError('Observed saved-head replay differs')
                receipts.append(dict(method=method,features=matrices[method].shape[1],candidate_score_hash=digest,exact_saved_replay=True))
    finally:sys.setprofile(None)
    rows=[dict(path=p,line=l,function=n,calls=count) for (p,l,n),count in sorted(calls.items())]
    result=dict(scope='production admission plus fold0 saved-model replay only; not independent mathematics',
        files=len({x['path'] for x in rows}),functions=len(rows),calls=rows,
        edges=[dict(caller=list(a),callee=list(b),calls=count) for (a,b),count in sorted(edges.items())],
        replay=receipts,network_connections_forbidden=True,no_fitting=True,
        no_graph_construction_in_ranking=True,holdout_measurements_read=False,
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'runtime-trace.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    lines=['# Observed saved-head runtime','',
        'This trace executes admission and fold-0 saved-head replay, with network connections blocked. '
        'It does not rerun the encoder, graph construction or model fitting.','',
        '| File and line | Function | Calls |','|---|---|---:|']
    for row in rows:
        path=row['path'].replace('\\','/')
        lines.append(f"| [{Path(path).name}:{row['line']}]({path}:{row['line']}) | `{row['function']}` | {row['calls']} |")
    (HERE/'RUNTIME_PATH.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('calls','edges')},indent=2))


if __name__=='__main__':main()
