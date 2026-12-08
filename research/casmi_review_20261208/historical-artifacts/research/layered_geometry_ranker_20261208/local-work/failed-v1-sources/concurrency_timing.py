"""Label-blind one/two-process GPU throughput check; never fits parameters."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='2'
from pathlib import Path
import hashlib
import json
import multiprocessing as mp
import time
import traceback

HERE=Path(__file__).resolve().parent


def worker(index,barrier,queue,repetitions):
    try:
        import numpy as np
        import torch
        from torch import nn
        import neural_train as nt
        import tensor_bank
        torch.set_num_threads(2)
        torch.manual_seed(628431)
        # Two workers together reserve at most36% of total GPU memory.
        torch.cuda.set_per_process_memory_fraction(.18)
        frozen=tensor_bank.read(tensor_bank.DEST/'freeze.json')
        sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
        model=nt.NeuralScorer(np.zeros(38),sizes).to('cuda')
        nn.init.normal_(model.graph.readout[-1].weight,std=.01)
        cache=nt.PreparedGraphCache(tensor_bank.load_query,max_bytes=256*1024**2)
        chunks=cache.get(9,'voracity',100000,250000)
        candidates=sum(c.end-c.start for c in chunks)
        before={key:value.detach().cpu().clone() for key,value in model.state_dict().items()}
        def forward(c):
            return model(c.batch.to('cuda'),torch.zeros((c.end-c.start,38),device='cuda',dtype=torch.float64),
                         torch.zeros(c.end-c.start,device='cuda',dtype=torch.float64))
        def step():
            model.zero_grad(set_to_none=True)
            result=nt.chunked_backward(forward,chunks,0)
            torch.cuda.synchronize()
            return result
        for _ in range(5):step()
        barrier.wait(timeout=180)
        torch.cuda.reset_peak_memory_stats()
        started=time.perf_counter();times=[];replay=0.
        for _ in range(repetitions):
            began=time.perf_counter();result=step();times.append(time.perf_counter()-began)
            replay=max(replay,result['max_replay_error'])
        finished=time.perf_counter()
        unchanged=all(torch.equal(value.detach().cpu(),before[key]) for key,value in model.state_dict().items())
        if not unchanged:raise AssertionError('timing changed a model parameter')
        queue.put(dict(ok=True,worker=index,candidates=candidates,query=9,repetitions=repetitions,
                       started=started,finished=finished,seconds=finished-started,
                       median_seconds=float(np.median(times)),all_seconds=times,
                       peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                       peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                       cache=cache.stats(),max_replay_error=replay,parameters_unchanged=unchanged))
    except BaseException:
        queue.put(dict(ok=False,worker=index,error=traceback.format_exc()))
        try:barrier.abort()
        except BaseException:pass


def phase(workers,repetitions=20):
    context=mp.get_context('spawn');barrier=context.Barrier(workers);queue=context.Queue()
    processes=[context.Process(target=worker,args=(i,barrier,queue,repetitions)) for i in range(workers)]
    for process in processes:process.start()
    records=[queue.get(timeout=300) for _ in processes]
    for process in processes:
        process.join(timeout=30)
        if process.is_alive():process.terminate();process.join();raise RuntimeError('timing worker did not exit')
    if not all(r['ok'] for r in records):raise RuntimeError(records)
    wall=max(r['finished'] for r in records)-min(r['started'] for r in records)
    result=dict(workers=workers,repetitions_per_worker=repetitions,wall_seconds=wall,
                gradient_queries=workers*repetitions,queries_per_second=workers*repetitions/wall,
                sum_peak_allocated_bytes=sum(r['peak_allocated_bytes'] for r in records),
                sum_peak_reserved_bytes=sum(r['peak_reserved_bytes'] for r in records),
                records=sorted(records,key=lambda r:r['worker']))
    print(json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)
    return result


def main():
    # Single, double, single brackets device/host load drift without selecting
    # a favorable trial. Every phase uses all q9 candidates and a planted index.
    phases=[phase(1),phase(2),phase(1)]
    single_mean=(phases[0]['queries_per_second']+phases[2]['queries_per_second'])/2
    result=dict(scope='opened q9 planted-index gradient timing, no parameter learning or ranking',
                seed=628431,cpu_threads_per_process=2,per_process_gpu_memory_fraction=.18,
                startup_and_five_warmups_excluded=True,phases=phases,
                two_over_single_throughput=phases[1]['queries_per_second']/single_mean,
                no_holdout_read=True,no_ranking_labels_read=True,
                source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest()
                               for name in ('layered_model.py','neural_train.py','concurrency_timing.py')})
    (HERE/'concurrency-timing.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(two_over_single_throughput=result['two_over_single_throughput'])),flush=True)


if __name__=='__main__':main()
