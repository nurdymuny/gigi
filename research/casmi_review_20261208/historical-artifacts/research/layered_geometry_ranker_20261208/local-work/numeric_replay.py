import os
os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
os.environ['OMP_NUM_THREADS']='2'
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['MKL_NUM_THREADS']='2'
from pathlib import Path
import sys,json,time,argparse,hashlib
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
import numpy as np
import torch
import neural_train as nt
import tensor_bank

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--deterministic',type=int,default=1);args=parser.parse_args()
    torch.set_num_threads(2);torch.use_deterministic_algorithms(bool(args.deterministic))
    frozen=tensor_bank.read(tensor_bank.DEST/'freeze.json');sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
    checkpoint=HERE/'local-work/neural-run-v1/fold-0/greedy/inner-epoch-4.pt'
    model=nt.NeuralScorer(np.zeros(38),sizes).to('cuda')
    model.load_state_dict(torch.load(checkpoint,map_location='cpu',weights_only=True));model.eval()
    cache=nt.PreparedGraphCache(tensor_bank.load_query,max_bytes=1024**3)
    rows=[]
    for qi in (123,418,0,9):
        chunks=cache.get(qi,'greedy',100000,250000);count=sum(c.end-c.start for c in chunks)
        def forward(c):
            return model(c.batch.to('cuda'),torch.zeros((c.end-c.start,38),device='cuda',dtype=torch.float64),
                         torch.zeros(c.end-c.start,device='cuda',dtype=torch.float64))
        records=[];reference_logits=reference_gradient=None
        for rep in range(5):
            model.zero_grad(set_to_none=True);torch.cuda.synchronize();start=time.perf_counter()
            record=nt.chunked_backward(forward,chunks,0);torch.cuda.synchronize();elapsed=time.perf_counter()-start
            gradient=torch.cat([p.grad.detach().flatten().cpu() for p in model.parameters() if p.grad is not None])
            logits=torch.from_numpy(record['logits'])
            if reference_logits is None:reference_logits=logits.clone();reference_gradient=gradient.clone()
            records.append(dict(seconds=elapsed,replay_error=record['max_replay_error'],
                                logits_equal=torch.equal(logits,reference_logits),gradients_equal=torch.equal(gradient,reference_gradient),
                                gradient_max_difference=float((gradient-reference_gradient).abs().max())))
        row=dict(query=qi,candidates=count,nodes=sum(len(c.batch.node_x) for c in chunks),
                 incidences=sum(len(c.batch.incidence_node) for c in chunks),chunks=len(chunks),repetitions=records,
                 warm_median_seconds=float(np.median([r['seconds'] for r in records[1:]])))
        rows.append(row);print(json.dumps(row),flush=True)
    result=dict(deterministic=bool(args.deterministic),workspace=os.environ['CUBLAS_WORKSPACE_CONFIG'],
                checkpoint_sha256=hashlib.sha256(checkpoint.read_bytes()).hexdigest(),records=rows,
                no_labels_read=True,no_parameter_updates=True,no_holdout_read=True)
    (HERE/f'numeric-replay-deterministic-{args.deterministic}.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
