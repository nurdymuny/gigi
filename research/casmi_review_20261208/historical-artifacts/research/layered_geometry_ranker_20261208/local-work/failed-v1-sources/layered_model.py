"""Trainable ragged layered factor-graph representation, before scalar readout.

No candidate identity, answer, original objective scalar or summary vector is an
input. Every supplied explanation, measured peak, layer, raw energy and relation
incidence is retained. This is a finite message-passing model with a learned SPD
edge metric, not a claim of universal graph identification or a physical manifold.
"""
from dataclasses import dataclass, fields
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

NODE_WIDTH=6
PEAK_WIDTH=3
LAYER_WIDTH=6
FACTOR_WIDTH=3
RELATION_TYPES=('within_parent','identity','ordered_energy')


def require(condition,message):
    if not bool(condition):raise ValueError(message)


def validate_graph(graph):
    """Validate a single candidate without changing or truncating its evidence."""
    if graph is None:return
    widths={'node_x':NODE_WIDTH,'peak_x':PEAK_WIDTH,'layer_x':LAYER_WIDTH,'factor_x':FACTOR_WIDTH}
    for name,width in widths.items():
        a=np.asarray(graph[name])
        require(a.ndim==2 and a.shape[1]==width and np.isfinite(a).all(),'invalid '+name)
    n,p,l,f=(len(graph[name]) for name in widths)
    require(np.all(np.asarray(graph['node_x'])[:,0]>=0),'negative node weight')
    require(np.all(np.asarray(graph['peak_x'])[:,0]>=0),'negative peak weight')
    require(np.all(np.asarray(graph['factor_x'])[:,:2]>=0),'negative factor weight/distance')
    if 'node_h_shift' in graph:
        shifts=np.asarray(graph['node_h_shift'])
        require(shifts.shape==(n,) and np.issubdtype(shifts.dtype,np.integer) and np.all(abs(shifts)<=2),'invalid hydrogen shift')
    for name,size,upper in (('node_peak',n,p),('node_layer',n,l),('peak_layer',p,l),('factor_type',f,3)):
        a=np.asarray(graph[name]);require(a.shape==(size,) and np.issubdtype(a.dtype,np.integer),'invalid '+name)
        require(np.all((a>=0)&(a<upper)),'out of range '+name)
    if n:require(np.array_equal(np.asarray(graph['peak_layer'])[graph['node_peak']],graph['node_layer']), 'node and peak layers differ')
    categories=np.asarray(graph['layer_categorical'])
    require(categories.shape==(l,3) and np.issubdtype(categories.dtype,np.integer) and np.all(categories>=0),'invalid layer_categorical')
    energies=np.asarray(graph['layer_energy_values']);ei=np.asarray(graph['layer_energy_index'])
    require(energies.ndim==1 and np.isfinite(energies).all() and np.all(energies>=0),'invalid raw energies')
    require(ei.shape==energies.shape and np.issubdtype(ei.dtype,np.integer) and np.all((ei>=0)&(ei<l)),'invalid energy index')
    incidence=np.asarray(graph['incidence_node']);e=len(incidence)
    for name,upper in (('incidence_node',n),('incidence_factor',f),('incidence_side',2)):
        a=np.asarray(graph[name]);require(a.shape==(e,) and np.issubdtype(a.dtype,np.integer),'invalid '+name)
        require(np.all((a>=0)&(a<upper)),'out of range '+name)
    iw=np.asarray(graph['incidence_weight'])
    require(iw.shape==(e,) and np.isfinite(iw).all() and np.all(iw>0),'invalid incidence_weight')
    if f:
        sides=np.asarray(graph['incidence_factor'])*2+np.asarray(graph['incidence_side'])
        require(np.all(np.bincount(sides,minlength=2*f)>0),'factor lacks a nonempty side')
        keys=np.stack([graph['incidence_factor'],graph['incidence_side'],graph['incidence_node']],axis=1)
        require(len(np.unique(keys,axis=0))==e,'duplicate relation incidence')


@dataclass
class LayeredBatch:
    node_x:torch.Tensor
    node_peak:torch.Tensor
    node_layer:torch.Tensor
    node_h_shift:torch.Tensor
    node_h_shift_known:torch.Tensor
    peak_x:torch.Tensor
    peak_layer:torch.Tensor
    layer_x:torch.Tensor
    layer_categorical:torch.Tensor
    layer_candidate:torch.Tensor
    layer_energy_values:torch.Tensor
    layer_energy_index:torch.Tensor
    factor_type:torch.Tensor
    factor_x:torch.Tensor
    incidence_factor:torch.Tensor
    incidence_node:torch.Tensor
    incidence_side:torch.Tensor
    incidence_weight:torch.Tensor
    selected:torch.Tensor
    selected_known:torch.Tensor
    candidates:int
    category_maxima:tuple

    def to(self,device):
        return LayeredBatch(**{f.name:(getattr(self,f.name).to(device) if torch.is_tensor(getattr(self,f.name)) else getattr(self,f.name)) for f in fields(self)})


def collate_graphs(graphs,selections=None,device='cpu'):
    """Concatenate complete candidate graphs; None means no measured graph.

    Selections are mappings with explicit selected and selected_known arrays.
    Unavailable solver assignments stay unknown; they do not become measured
    all-false assignments. Global indices are rebuilt without clipping evidence.
    """
    graphs=list(graphs)
    if selections is None:selections=[None]*len(graphs)
    require(len(selections)==len(graphs),'selection/candidate axes differ')
    names=[f.name for f in fields(LayeredBatch) if f.name not in ('candidates','category_maxima')];parts={k:[] for k in names}
    no=po=lo=fo=0
    widths={'node_x':6,'peak_x':3,'layer_x':6,'layer_categorical':3,'factor_x':3}
    integer={'node_peak','node_layer','node_h_shift','peak_layer','layer_categorical','layer_candidate','layer_energy_index','factor_type','incidence_factor','incidence_node','incidence_side'}
    for ci,(g,selection) in enumerate(zip(graphs,selections)):
        if g is None:continue
        validate_graph(g);n,p,l,f=(len(g[k]) for k in ('node_x','peak_x','layer_x','factor_x'))
        for key in ('node_x','peak_x','layer_x','layer_categorical','factor_x','factor_type','incidence_side','incidence_weight','layer_energy_values'):
            parts[key].append(np.asarray(g[key]))
        for key,offset in (('node_peak',po),('node_layer',lo),('peak_layer',lo),('layer_energy_index',lo),('incidence_factor',fo),('incidence_node',no)):
            parts[key].append(np.asarray(g[key])+offset)
        parts['node_h_shift'].append(np.asarray(g.get('node_h_shift',np.zeros(n,np.int64))))
        parts['node_h_shift_known'].append(np.full(n,'node_h_shift' in g,np.float32))
        parts['layer_candidate'].append(np.full(l,ci,np.int64))
        if selection is None and 'selected' in g:selection=g
        if selection is None:chosen=known=np.zeros(n,np.bool_)
        else:
            chosen=np.asarray(selection['selected']);known=np.asarray(selection['selected_known'])
            require(chosen.shape==known.shape==(n,) and chosen.dtype==known.dtype==np.bool_,'explicit boolean selection required')
            require(np.all(~chosen|known),'unknown selection cannot claim selected')
        parts['selected'].append(chosen);parts['selected_known'].append(known)
        no+=n;po+=p;lo+=l;fo+=f
    values={}
    for key,arrays in parts.items():
        a=np.concatenate(arrays,axis=0) if arrays else np.empty((0,widths[key]) if key in widths else (0,))
        dtype=torch.long if key in integer else torch.float32
        values[key]=torch.as_tensor(np.ascontiguousarray(a),dtype=dtype,device=device)
    categories=np.concatenate(parts['layer_categorical'],axis=0) if parts['layer_categorical'] else np.zeros((0,3),int)
    maxima=tuple(int(categories[:,i].max()) if len(categories) else 0 for i in range(3))
    return LayeredBatch(**values,candidates=len(graphs),category_maxima=maxima)


def validate_category_bounds(batch,sizes):
    """CPU metadata derived at validated collation; avoids GPU .item() syncs."""
    for actual,size in zip(batch.category_maxima,sizes):
        require(actual<size,'condition vocabulary exceeded')


def segment_sum(values,index,size):
    result=values.new_zeros((size,)+values.shape[1:])
    return result.index_add(0,index,values)


def segment_mean(values,index,size,weights=None):
    w=values.new_ones(len(values)) if weights is None else weights
    total=segment_sum(values*w[:,None],index,size)
    mass=segment_sum(w,index,size)
    return total/mass.clamp_min(1e-12)[:,None],mass


def mlp(inputs,hidden,outputs=None):
    return nn.Sequential(nn.Linear(inputs,hidden),nn.Tanh(),nn.Linear(hidden,outputs or hidden),nn.Tanh())


class LayeredRanker(nn.Module):
    def __init__(self,hidden=16,layers=2,categorical_sizes=(32,32,32)):
        super().__init__()
        require(hidden>=4 and layers>=2,'at least two graph layers and four hidden coordinates required')
        require(len(categorical_sizes)==3 and min(categorical_sizes)>0,'three explicit condition vocabularies required')
        self.hidden=hidden;self.layers=layers;self.categorical_sizes=tuple(categorical_sizes)
        self.categories=nn.ModuleList([nn.Embedding(int(size),4,padding_idx=0) for size in categorical_sizes])
        self.layer_encoder=mlp(18,hidden)
        self.raw_energy_encoder=mlp(2,hidden)
        self.energy_combine=mlp(2*hidden+1,hidden)
        self.peak_encoder=mlp(3,hidden)
        self.h_shift_embedding=nn.Embedding(6,4,padding_idx=0)
        self.node_encoder=mlp(12+2*hidden,hidden)
        self.relation_embedding=nn.Embedding(3,4)
        self.direction_embedding=nn.Embedding(3,4)
        self.metric_raw=nn.Parameter(torch.zeros(4,4))
        self.factor_messages=nn.ModuleList([mlp(2*hidden+13,hidden) for _ in range(layers)])
        self.node_updates=nn.ModuleList([mlp(4*hidden,hidden) for _ in range(layers)])
        self.peak_updates=nn.ModuleList([mlp(2*hidden+1,hidden) for _ in range(layers)])
        self.layer_update=mlp(3*hidden+2,hidden)
        self.attention=nn.Linear(hidden,1)
        self.readout=nn.Sequential(nn.Linear(2*hidden+1,hidden),nn.Tanh(),nn.Linear(hidden,1))

    def metric_matrix(self):
        lower=torch.tril(self.metric_raw,-1)+torch.diag(F.softplus(torch.diagonal(self.metric_raw))+.1)
        return lower@lower.T

    def _layer_states(self,b):
        validate_category_bounds(b,self.categorical_sizes)
        categories=torch.cat([embedding(b.layer_categorical[:,i]) for i,embedding in enumerate(self.categories)],dim=1)
        base=self.layer_encoder(torch.cat([b.layer_x,categories],dim=1))
        energy=torch.stack([b.layer_energy_values,b.layer_energy_values.square()],dim=1)
        encoded=self.raw_energy_encoder(energy)
        emean,counts=segment_mean(encoded,b.layer_energy_index,len(b.layer_x))
        esquare,_=segment_mean(encoded.square(),b.layer_energy_index,len(b.layer_x))
        raw_state=self.energy_combine(torch.cat([emean,esquare,torch.log1p(counts)[:,None]],dim=1))
        raw_state=raw_state*(counts>0)[:,None]
        return base+raw_state

    def _relation_messages(self,b,h,depth):
        if not len(b.factor_x):return torch.zeros_like(h)
        nodes=b.incidence_node;factor=b.incidence_factor;side=b.incidence_side
        side_id=2*factor+side;opposite=2*factor+(1-side)
        states,mass=segment_mean(h[nodes],side_id,2*len(b.factor_x),b.incidence_weight)
        layer=b.node_layer[nodes]
        geom=torch.stack([b.node_x[nodes,1],b.node_x[nodes,3],b.layer_x[layer,0],b.node_x[nodes,0]],dim=1)
        other,_=segment_mean(geom,side_id,2*len(b.factor_x),b.incidence_weight)
        delta=geom-other[opposite]
        delta=delta.clone()
        delta[:,2]=b.factor_x[factor,1]*b.factor_x[factor,2]
        known_mz,_=segment_mean(b.node_x[nodes,5:6],side_id,2*len(b.factor_x),b.incidence_weight)
        delta[:,1]*=b.node_x[nodes,5]*(known_mz[opposite,0]>.99999)
        metric=self.metric_matrix()
        gate=torch.exp(-.5*((delta@metric)*delta).sum(1).clamp(max=50.))
        kind=b.factor_type[factor]
        direction=torch.where(kind==1,torch.zeros_like(side),side+1)
        physical=torch.cat([b.factor_x[factor],torch.log1p(mass[side_id])[:,None],torch.log1p(mass[opposite])[:,None]],dim=1)
        descriptor=torch.cat([states[side_id],states[opposite],self.relation_embedding(kind),self.direction_embedding(direction),physical],dim=1)
        message=self.factor_messages[depth](descriptor)*gate[:,None]
        messages,_=segment_mean(message,nodes,len(h),b.incidence_weight)
        return messages

    def forward(self,b):
        if not len(b.layer_x):return self.metric_raw.sum()*0.+self.metric_raw.new_zeros(b.candidates)
        layer=self._layer_states(b);peak=self.peak_encoder(b.peak_x)
        selected=torch.stack([b.selected,b.selected_known],dim=1)
        shift_index=torch.where(b.node_h_shift_known>0,b.node_h_shift+3,torch.zeros_like(b.node_h_shift))
        shifts=self.h_shift_embedding(shift_index)
        h=self.node_encoder(torch.cat([b.node_x,selected,shifts,peak[b.node_peak],layer[b.node_layer]],dim=1))
        for depth in range(self.layers):
            relation=self._relation_messages(b,h,depth)
            h=h+self.node_updates[depth](torch.cat([h,relation,peak[b.node_peak],layer[b.node_layer]],dim=1))/(depth+1.)
            per_peak,alternatives=segment_mean(h,b.node_peak,len(peak))
            peak=peak+self.peak_updates[depth](torch.cat([peak,per_peak,torch.log1p(alternatives)[:,None]],dim=1))/(depth+1.)
        layer_peaks,peak_mass=segment_mean(peak,b.peak_layer,len(layer),b.peak_x[:,0])
        layer_nodes,node_count=segment_mean(h,b.node_layer,len(layer))
        layer=self.layer_update(torch.cat([layer,layer_peaks,layer_nodes,torch.log1p(peak_mass)[:,None],torch.log1p(node_count)[:,None]],dim=1))
        mean,count=segment_mean(layer,b.layer_candidate,b.candidates)
        attention=self.attention(layer).squeeze(1)
        maximum=attention.new_full((b.candidates,),-torch.inf).scatter_reduce(0,b.layer_candidate,attention,reduce='amax',include_self=True)
        weights=torch.exp(attention-maximum[b.layer_candidate])
        weighted,_=segment_mean(layer,b.layer_candidate,b.candidates,weights)
        score=self.readout(torch.cat([mean,weighted,torch.log1p(count)[:,None]],dim=1)).squeeze(1)
        return torch.where(count>0,score,torch.zeros_like(score))
