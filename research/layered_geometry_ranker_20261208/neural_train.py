"""Exact full-candidate listwise training with bounded graph chunks.

Chunking changes memory use, not the softmax denominator. First-pass logits for
the entire query determine p-y; a second deterministic pass accumulates that
exact gradient without holding all candidate graphs' activations at once.
"""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='2'
_WORKSPACE_BEFORE_IMPORT=os.environ.get('CUBLAS_WORKSPACE_CONFIG')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
from collections import OrderedDict
from dataclasses import dataclass,asdict,fields
from pathlib import Path
import copy
import json
import time
import numpy as np
import torch
from torch import nn
from layered_model import LayeredRanker,collate_graphs
_CUDA_INITIALIZED_AT_IMPORT=torch.cuda.is_initialized()


def require(value,message):
    if not bool(value):raise ValueError(message)


def configure_runtime():
    """Select deterministic reductions before constructing CUDA state.

    Full-query two-pass gradients require the same parameterized forward map
    twice. Atomic CUDA scatter/index accumulation otherwise changes rounding
    between passes. The replay guard remains independent of this setup.
    """
    require(not (_CUDA_INITIALIZED_AT_IMPORT and _WORKSPACE_BEFORE_IMPORT!=':4096:8'),
            'CUDA was initialized before CUBLAS_WORKSPACE_CONFIG=:4096:8; restart this process')
    require(os.environ.get('CUBLAS_WORKSPACE_CONFIG')==':4096:8',
            'CUBLAS_WORKSPACE_CONFIG must be :4096:8 before CUDA initialization; restart with that environment')
    torch.use_deterministic_algorithms(True)
    return dict(deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
                deterministic_warn_only=torch.is_deterministic_algorithms_warn_only_enabled(),
                cublas_workspace_config=os.environ['CUBLAS_WORKSPACE_CONFIG'],
                cuda_initialized_when_module_loaded=_CUDA_INITIALIZED_AT_IMPORT,
                replay_absolute_tolerance=1e-6)


@dataclass(frozen=True)
class NeuralConfig:
    method:str='voracity'
    device:str='cuda'
    epochs:int=4
    checkpoints:tuple=(0,1,2,4)
    lr:float=3e-4
    weight_decay:float=1e-3
    seed:int=628431
    max_nodes:int=100000
    max_incidences:int=250000
    hidden:int=16
    layers:int=2
    cache_bytes:int=12*1024**3


def validate_roles(training,validation,n):
    require(len(training)==len(set(training)) and len(validation)==len(set(validation)),'duplicate role identity')
    require(not set(training)&set(validation),'training/validation overlap')
    require(all(isinstance(i,(int,np.integer)) and 0<=i<n for i in list(training)+list(validation)),'query outside admitted layout')


def method_evidence(graphs,selections,method):
    require(method in ('greedy','voracity','milp','selection_blind','unlinked'),'unknown neural method')
    if method in ('selection_blind','unlinked'):
        selected=[dict(selected=np.zeros(len(g['node_x']) if g is not None else 0,bool),
                       selected_known=np.zeros(len(g['node_x']) if g is not None else 0,bool)) for g in graphs]
        if method=='selection_blind':return graphs,selected
    else:
        require(method in selections and len(selections[method])==len(graphs),'method selection axis differs')
        return graphs,selections[method]
    result=[]
    for graph in graphs:
        if graph is None:result.append(None);continue
        g=dict(graph)
        for key in ('factor_type','incidence_factor','incidence_node','incidence_side'):
            g[key]=np.empty(0,dtype=np.int64)
        g['factor_x']=np.empty((0,3),dtype=np.float64);g['incidence_weight']=np.empty(0,dtype=np.float64)
        result.append(g)
    return result,selected


def partition_candidates(graphs,max_nodes=100000,max_incidences=250000):
    require(max_nodes>0 and max_incidences>0,'positive chunk budgets required')
    chunks=[];start=0;nodes=edges=0
    for i,g in enumerate(graphs):
        n=len(g['node_x']) if g is not None else 0;e=len(g['incidence_node']) if g is not None else 0
        if i>start and (nodes+n>max_nodes or edges+e>max_incidences):
            chunks.append((start,i));start=i;nodes=edges=0
        nodes+=n;edges+=e
        if nodes>max_nodes or edges>max_incidences:
            chunks.append((start,i+1));start=i+1;nodes=edges=0
    if start<len(graphs):chunks.append((start,len(graphs)))
    require([i for a,b in chunks for i in range(a,b)]==list(range(len(graphs))),'chunking lost candidates')
    return chunks


@dataclass
class PreparedChunk:
    start:int
    end:int
    batch:object


class PreparedGraphCache:
    """LRU of already validated/collated CPU tensors, bounded by tensor bytes."""
    def __init__(self,loader,max_bytes=12*1024**3):
        self.loader=loader;self.max_bytes=int(max_bytes);self.entries=OrderedDict();self.bytes=0
        self.hits=self.misses=0

    def get(self,qi,method,max_nodes,max_incidences):
        key=(int(qi),method,int(max_nodes),int(max_incidences))
        if key in self.entries:
            self.hits+=1;value,size=self.entries.pop(key);self.entries[key]=(value,size);return value
        self.misses+=1;graphs,selections=self.loader(qi)
        graphs,selected=method_evidence(graphs,selections,method)
        chunks=[PreparedChunk(a,b,collate_graphs(graphs[a:b],selected[a:b])) for a,b in partition_candidates(graphs,max_nodes,max_incidences)]
        size=sum(getattr(c.batch,f.name).numel()*getattr(c.batch,f.name).element_size()
                 for c in chunks for f in fields(c.batch) if torch.is_tensor(getattr(c.batch,f.name)))
        while self.entries and self.bytes+size>self.max_bytes:
            _,(_,removed)=self.entries.popitem(last=False);self.bytes-=removed
        if size<=self.max_bytes:self.entries[key]=(chunks,size);self.bytes+=size
        return chunks

    def stats(self):return dict(entries=len(self.entries),tensor_bytes=self.bytes,hits=self.hits,misses=self.misses)


class NeuralScorer(nn.Module):
    def __init__(self,head_coefficients,categorical_sizes,hidden=16,layers=2):
        super().__init__()
        coefficients=torch.as_tensor(np.asarray(head_coefficients),dtype=torch.float64)
        require(coefficients.ndim==1 and torch.isfinite(coefficients).all(),'invalid common head')
        self.common_head=nn.Parameter(coefficients.clone())
        self.graph=LayeredRanker(hidden=hidden,layers=layers,categorical_sizes=categorical_sizes)
        # The reference common head is exact at epoch zero.
        nn.init.zeros_(self.graph.readout[-1].weight);nn.init.zeros_(self.graph.readout[-1].bias)

    def forward(self,batch,common,offset):
        graph=self.graph(batch)
        return offset+common@self.common_head+graph.to(dtype=torch.float64)


def chunked_backward(forward,chunks,truth_index,loss_scale=1.,context=None):
    """Accumulate the full-query loss gradient; caller owns zero_grad/step.

    The callable must be deterministic and parameter state must remain fixed
    between passes. Scores and normalizer are float64; graph kernels may use
    float32. Recomputed logits are checked before accepting each gradient.
    """
    require(np.isfinite(loss_scale) and loss_scale>0,'positive loss scale required')
    with torch.no_grad():parts=[forward(chunk).detach().to('cpu',torch.float64) for chunk in chunks]
    require(parts and all(x.ndim==1 and torch.isfinite(x).all() for x in parts),'finite candidate logits required')
    joined=torch.cat(parts);n=len(joined)
    require(0<=truth_index<n,'truth outside candidate universe')
    probabilities=torch.softmax(joined,dim=0)
    residual=probabilities.clone();residual[truth_index]-=1.
    loss=float((torch.logsumexp(joined,dim=0)-joined[truth_index]).item())
    cursor=0;max_replay_error=0.
    for chunk_number,(chunk,saved) in enumerate(zip(chunks,parts),start=1):
        scores=forward(chunk)
        require(scores.shape==saved.shape,'second pass changed candidate count')
        actual=scores.detach().to('cpu',torch.float64)
        error=float(torch.max(torch.abs(actual-saved))) if len(actual) else 0.
        max_replay_error=max(max_replay_error,error)
        require(error<=1e-6,f'nondeterministic two-pass scores: max_abs_error={error:.17g}; limit=1e-6; '
                f'chunk={chunk_number}/{len(parts)}; candidates=[{cursor},{cursor+len(saved)}); context={json.dumps(context or {})}')
        derivative=residual[cursor:cursor+len(saved)].to(device=scores.device,dtype=scores.dtype)*loss_scale
        torch.sum(scores*derivative).backward()
        cursor+=len(saved)
    require(cursor==n,'gradient omitted candidates')
    return dict(loss=loss,candidates=n,chunks=len(parts),max_replay_error=max_replay_error,
                probability_sum=float(probabilities.sum()),logits=joined.numpy())


def _forward_query(model,chunks,common,baseline,device):
    with torch.no_grad():
        return torch.cat([model(c.batch.to(device),torch.as_tensor(common[c.start:c.end],device=device,dtype=torch.float64),
                               torch.as_tensor(baseline[c.start:c.end],device=device,dtype=torch.float64)).detach().cpu() for c in chunks]).numpy() if chunks else np.zeros(0)


def evaluate(model,query_ids,*,data,baseline,common,cache,config):
    previous=model.training;model.eval();result=np.full(len(baseline),np.nan);ranks={};rr={}
    final=model.graph.readout[-1]
    zero_graph=bool(torch.count_nonzero(final.weight)==0 and torch.count_nonzero(final.bias)==0)
    for qi in query_ids:
        a,b=map(int,data.starts[qi:qi+2])
        if zero_graph:
            # Exact algebraic epoch-zero shortcut; trained graph heads still run.
            with torch.no_grad():
                score=(torch.as_tensor(baseline[a:b],device=config.device,dtype=torch.float64)+
                       torch.as_tensor(common[a:b],device=config.device,dtype=torch.float64)@model.common_head).cpu().numpy()
        else:
            chunks=cache.get(qi,config.method,config.max_nodes,config.max_incidences)
            require(sum(c.end-c.start for c in chunks)==b-a,'graph/candidate layout differs')
            score=_forward_query(model,chunks,common[a:b],baseline[a:b],config.device)
        result[a:b]=score
        candidates=data.groups[qi]['candidates'];truth=data.groups[qi]['key']
        order=sorted(range(len(score)),key=lambda j:(-float(score[j]),candidates[j]))
        rank=(order.index(candidates.index(truth))+1) if truth in candidates else None
        ranks[int(qi)]=rank;rr[int(qi)]=1./rank if rank is not None and rank<=25 else 0.
    model.train(previous)
    return dict(scores=result,ranks=ranks,rr=rr,mrr=float(np.mean(list(rr.values()))) if rr else None)


def _state(model):return {name:value.detach().cpu().clone() for name,value in model.state_dict().items()}


def fit(training_ids,validation_ids,*,data,baseline,common,head_coefficients,categorical_sizes,cache,config=NeuralConfig(),on_checkpoint=None):
    runtime=configure_runtime()
    training_ids=list(training_ids);validation_ids=list(validation_ids);validate_roles(training_ids,validation_ids,len(data.groups))
    training_ids=list(map(int,training_ids));validation_ids=list(map(int,validation_ids))
    require(config.epochs>=0 and config.epochs<=4,'declared maximum is four epochs')
    require(config.method in ('greedy','voracity','milp','selection_blind','unlinked'),'unknown method')
    baseline=np.asarray(baseline,dtype=np.float64);common=np.asarray(common,dtype=np.float64)
    require(baseline.shape==(int(data.starts[-1]),) and common.shape==(len(baseline),len(head_coefficients)),'candidate axes differ')
    required=np.concatenate([np.arange(data.starts[i],data.starts[i+1]) for i in training_ids+validation_ids]) if training_ids or validation_ids else np.zeros(0,int)
    require(np.isfinite(baseline[required]).all() and np.isfinite(common[required]).all(),'nonfinite admitted scores/features')
    torch.manual_seed(config.seed);np.random.seed(config.seed)
    model=NeuralScorer(head_coefficients,categorical_sizes,config.hidden,config.layers).to(config.device)
    require(not any(isinstance(m,(nn.Dropout,nn.modules.batchnorm._BatchNorm)) for m in model.modules()),'two-pass model must not use stochastic/stateful normalization')
    if not isinstance(cache,PreparedGraphCache):cache=PreparedGraphCache(cache,config.cache_bytes)
    optimizer=torch.optim.AdamW(model.parameters(),lr=config.lr,weight_decay=config.weight_decay)
    graph_named=list(model.graph.named_parameters())
    gradient_segments=torch.repeat_interleave(torch.arange(len(graph_named),device=config.device),
        torch.tensor([p.numel() for _,p in graph_named],device=config.device))
    history=[];checkpoints={};began=time.perf_counter()
    def checkpoint(epoch):
        evaluation=evaluate(model,validation_ids,data=data,baseline=baseline,common=common,cache=cache,config=config) if validation_ids else None
        record=dict(epoch=epoch,state_dict=_state(model),validation_mrr=evaluation['mrr'] if evaluation else None,
                    validation_rr=evaluation['rr'] if evaluation else {},seconds=time.perf_counter()-began)
        checkpoints[epoch]=record
        if on_checkpoint:on_checkpoint(record)
    checkpoint(0)
    for epoch in range(1,config.epochs+1):
        model.train();order=np.random.default_rng(config.seed+epoch).permutation(training_ids)
        losses=[];gradients=[];max_replay=0.;eligible=skipped=0;first_graph_gradient=None
        max_graph_gradient=torch.zeros(len(graph_named),device=config.device)
        for qi_ in order:
            qi=int(qi_);a,b=map(int,data.starts[qi:qi+2]);g=data.groups[qi]
            if b-a<=1 or g['key'] not in g['candidates']:skipped+=1;continue
            truth=g['candidates'].index(g['key']);chunks=cache.get(qi,config.method,config.max_nodes,config.max_incidences)
            require(sum(c.end-c.start for c in chunks)==b-a,'graph/candidate layout differs')
            x=common[a:b];offset=baseline[a:b]
            def forward(chunk):
                return model(chunk.batch.to(config.device),torch.as_tensor(x[chunk.start:chunk.end],device=config.device,dtype=torch.float64),
                             torch.as_tensor(offset[chunk.start:chunk.end],device=config.device,dtype=torch.float64))
            optimizer.zero_grad(set_to_none=True)
            record=chunked_backward(forward,chunks,truth,context=dict(query=qi,method=config.method,epoch=epoch))
            norm=float(torch.sqrt(sum(p.grad.detach().double().square().sum() for p in model.parameters() if p.grad is not None)))
            require(np.isfinite(norm),'nonfinite gradient')
            if first_graph_gradient is None:first_graph_gradient={name:float(p.grad.norm()) if p.grad is not None else None for name,p in model.graph.named_parameters()}
            flat_gradient=torch.cat([p.grad.detach().reshape(-1) if p.grad is not None else torch.zeros_like(p).reshape(-1) for _,p in graph_named])
            per_parameter=flat_gradient.new_zeros(len(graph_named)).index_add(0,gradient_segments,flat_gradient.square()).sqrt()
            max_graph_gradient=torch.maximum(max_graph_gradient,per_parameter)
            optimizer.step();eligible+=1;losses.append(record['loss']);gradients.append(norm);max_replay=max(max_replay,record['max_replay_error'])
        row=dict(epoch=epoch,training_queries=len(training_ids),fitted_queries=eligible,skipped_no_supervised_contrast=skipped,
                 mean_training_loss=float(np.mean(losses)) if losses else None,max_gradient_norm=max(gradients,default=0.),
                 max_two_pass_replay_error=max_replay,first_graph_gradient=first_graph_gradient,
                 max_graph_gradient={name:float(value) for (name,_),value in zip(graph_named,max_graph_gradient.detach().cpu())},
                 seconds=time.perf_counter()-began,cache=cache.stats())
        history.append(row);print(json.dumps({k:v for k,v in row.items() if k not in ('first_graph_gradient','max_graph_gradient')}),flush=True)
        if epoch in config.checkpoints or epoch==config.epochs:checkpoint(epoch)
    selected=max(checkpoints,key=lambda e:(checkpoints[e]['validation_mrr'],-e)) if validation_ids else config.epochs
    model.load_state_dict(checkpoints[selected]['state_dict']);model.eval()
    return dict(model=model,selected_epoch=selected,checkpoints=checkpoints,history=history,config=asdict(config),
                training_ids=training_ids,validation_ids=validation_ids,cache=cache,
                seconds=time.perf_counter()-began,all_candidate_denominator=True,runtime=runtime)


def benchmark(query_ids=(0,9,34),device='cuda',max_nodes=100000,max_incidences=250000):
    """Timing/gradient smoke check only; planted target index zero, no accuracy score."""
    import tensor_bank
    configure_runtime()
    frozen=tensor_bank.read(tensor_bank.DEST/'freeze.json');sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
    torch.set_num_threads(2);torch.manual_seed(628431)
    model=NeuralScorer(np.zeros(38),sizes).to(device)
    nn.init.normal_(model.graph.readout[-1].weight,std=.01)
    cache=PreparedGraphCache(tensor_bank.load_query);records=[]
    for qi in query_ids:
        start=time.perf_counter();chunks=cache.get(qi,'voracity',max_nodes,max_incidences);prepared=time.perf_counter()-start
        n=sum(c.end-c.start for c in chunks)
        if device.startswith('cuda'):torch.cuda.reset_peak_memory_stats()
        def forward(c):return model(c.batch.to(device),torch.zeros((c.end-c.start,38),device=device,dtype=torch.float64),torch.zeros(c.end-c.start,device=device,dtype=torch.float64))
        model.zero_grad(set_to_none=True)
        if device.startswith('cuda'):torch.cuda.synchronize()
        timings=[]
        for repeat in range(3):
            model.zero_grad(set_to_none=True)
            start=time.perf_counter();result=chunked_backward(forward,chunks,0)
            if device.startswith('cuda'):torch.cuda.synchronize()
            timings.append(time.perf_counter()-start)
        elapsed=float(np.median(timings[1:]))
        record=dict(query=qi,candidates=n,chunks=len(chunks),nodes=sum(len(c.batch.node_x) for c in chunks),
                    incidences=sum(len(c.batch.incidence_node) for c in chunks),prepare_seconds=prepared,
                    two_pass_seconds=elapsed,all_repeat_seconds=timings,gradient_loss=result['loss'],max_replay_error=result['max_replay_error'],
                    peak_gpu_bytes=torch.cuda.max_memory_allocated() if device.startswith('cuda') else None)
        records.append(record);print(json.dumps(record),flush=True)
    receipt=dict(scope='opened bank timing smoke test; planted index0 target, no ranking evaluation',device=device,max_nodes=max_nodes,max_incidences=max_incidences,records=records,
                 cache=cache.stats(),no_holdout_read=True)
    (Path(__file__).parent/f'neural-benchmark-{max_nodes}-{max_incidences}.json').write_text(json.dumps(receipt,indent=2)+'\n')
    return receipt


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--benchmark',action='store_true');parser.add_argument('--device',default='cuda')
    parser.add_argument('--max-nodes',type=int,default=100000);parser.add_argument('--max-incidences',type=int,default=250000)
    args=parser.parse_args()
    if args.benchmark:benchmark(device=args.device,max_nodes=args.max_nodes,max_incidences=args.max_incidences)
