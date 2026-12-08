"""Concurrent deterministic replay of frozen trained weights; no fitting."""
import os
os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='2'
from pathlib import Path
import multiprocessing as mp
import hashlib,json,time,traceback
HERE=Path(__file__).resolve().parent


def worker(index,barrier,queue):
    try:
        import numpy as np
        import torch
        import neural_train as nt
        import tensor_bank
        torch.set_num_threads(2);runtime=nt.configure_runtime()
        torch.cuda.set_per_process_memory_fraction(.18)
        frozen=tensor_bank.read(tensor_bank.DEST/'freeze.json');sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
        checkpoint=HERE/'local-work/neural-run-v1/fold-0/greedy/inner-epoch-4.pt'
        state=torch.load(checkpoint,map_location='cpu',weights_only=True)
        model=nt.NeuralScorer(np.zeros(38),sizes).to('cuda');model.load_state_dict(state);model.eval()
        cache=nt.PreparedGraphCache(tensor_bank.load_query,max_bytes=512*1024**2)
        chunks=cache.get(123,'greedy',100000,250000)
        def forward(c):
            return model(c.batch.to('cuda'),torch.zeros((c.end-c.start,38),device='cuda',dtype=torch.float64),
                         torch.zeros(c.end-c.start,device='cuda',dtype=torch.float64))
        def step():
            model.zero_grad(set_to_none=True)
            result=nt.chunked_backward(forward,chunks,0,context=dict(query=123,method='replay_only',worker=index))
            gradients=torch.cat([p.grad.detach().flatten().cpu() for p in model.parameters() if p.grad is not None])
            return result,gradients
        first,reference=step();barrier.wait(timeout=120);torch.cuda.reset_peak_memory_stats()
        began=time.perf_counter();records=[]
        for repetition in range(5):
            start=time.perf_counter();result,gradient=step();torch.cuda.synchronize()
            record=dict(seconds=time.perf_counter()-start,replay_error=result['max_replay_error'],
                        logits_equal=np.array_equal(first['logits'],result['logits']),gradients_equal=torch.equal(reference,gradient))
            if not(record['replay_error']==0. and record['logits_equal'] and record['gradients_equal']):raise AssertionError(record)
            records.append(record)
        ended=time.perf_counter()
        if not all(torch.equal(value.detach().cpu(),state[key]) for key,value in model.state_dict().items()):
            raise AssertionError('a parameter changed during replay')
        queue.put(dict(ok=True,worker=index,runtime=runtime,records=records,started=began,finished=ended,
                       candidates=len(first['logits']),chunks=len(chunks),parameters_unchanged=True,
                       scores_sha256=hashlib.sha256(first['logits'].tobytes()).hexdigest(),
                       gradients_sha256=hashlib.sha256(reference.numpy().tobytes()).hexdigest(),
                       peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved()))
    except BaseException:
        queue.put(dict(ok=False,worker=index,error=traceback.format_exc()))
        try:barrier.abort()
        except BaseException:pass


def main():
    context=mp.get_context('spawn');barrier=context.Barrier(2);queue=context.Queue()
    processes=[context.Process(target=worker,args=(i,barrier,queue)) for i in range(2)]
    for p in processes:p.start()
    records=[queue.get(timeout=180) for p in processes]
    for p in processes:p.join(timeout=30)
    if not all(r['ok'] for r in records):raise RuntimeError(records)
    if len({r['scores_sha256'] for r in records})!=1 or len({r['gradients_sha256'] for r in records})!=1:
        raise AssertionError('independent workers disagree')
    wall=max(r['finished'] for r in records)-min(r['started'] for r in records)
    receipt=dict(scope='two independent CUDA processes replay trained weights without learning or labels',
                 query=123,workers=2,repetitions_per_worker=5,wall_seconds=wall,gradient_queries_per_second=10/wall,
                 exact_scores_and_gradients_between_workers=True,records=sorted(records,key=lambda r:r['worker']),
                 combined_peak_allocated_bytes=sum(r['peak_allocated_bytes'] for r in records),
                 combined_peak_reserved_bytes=sum(r['peak_reserved_bytes'] for r in records),
                 no_holdout_read=True,no_ranking_labels_read=True,no_parameter_updates=True,
                 source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in
                                ('neural_train.py','layered_model.py','concurrency_replay_v2.py')})
    (HERE/'concurrency-replay-v2.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
