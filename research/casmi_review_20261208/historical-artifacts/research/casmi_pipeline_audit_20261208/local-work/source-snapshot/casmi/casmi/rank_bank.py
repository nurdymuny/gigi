"""Pre-screen contrast catalog. Approximate pair discovery, exact reversible maps.

Every original coordinate survives in a bounded block. Discovery is not a proof
of chemical usefulness; it samples training queries and keeps unpaired features.
"""
from dataclasses import dataclass
import numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
from scipy.special import softmax


@dataclass
class ContrastBank:
    scale: np.ndarray
    pairs: list
    priority: np.ndarray
    feature_ids: tuple
    measured_queries: list

    def materialize(self,x,columns,feature_ids=None):
        if x.shape[1]!=len(self.scale) or (feature_ids is not None and tuple(feature_ids)!=self.feature_ids):
            raise ValueError('bank feature identity/order differs')
        columns=list(columns)
        if len(set(columns))!=len(columns) or any(j<0 or j>=len(self.scale) for j in columns):raise ValueError('unknown or repeated feature')
        value=x[:,columns].toarray()/self.scale[columns]
        if not np.isfinite(value).all():raise ValueError('finite bank measurements required')
        position={j:i for i,j in enumerate(columns)}
        for pair in self.pairs:
            a,b=pair['columns'];s=pair['sign']
            if a not in position and b not in position:continue
            raw=x[:,[a,b]].toarray()/self.scale[[a,b]]
            if a in position:value[:,position[a]]=(raw[:,0]+s*raw[:,1])/np.sqrt(2)
            if b in position:value[:,position[b]]=(raw[:,0]-s*raw[:,1])/np.sqrt(2)
        return value

    def inverse(self,z):
        if z.shape[1]!=len(self.scale):raise ValueError('inverse needs the full coordinate catalog')
        raw=np.array(z,copy=True)
        for pair in self.pairs:
            a,b=pair['columns'];s=pair['sign']
            raw[:,a]=(z[:,a]+z[:,b])/np.sqrt(2);raw[:,b]=s*(z[:,a]-z[:,b])/np.sqrt(2)
        return raw*self.scale

    def footprint(self,columns):
        result=set(columns)
        for p in self.pairs:
            if result.intersection(p['columns']):result.update(p['columns'])
        return sorted(result)

    def blocks(self,width=64):
        if not 2<=width<=64:raise ValueError('block width must be 2..64 to preserve paired coordinates')
        groups=[tuple(p['columns']) for p in self.pairs];paired={j for g in groups for j in g}
        groups += [(j,) for j in range(len(self.scale)) if j not in paired]
        groups.sort(key=lambda g:(-max(self.priority[list(g)]),g))
        blocks=[];block=[]
        for g in groups:
            if len(block)+len(g)>width:blocks.append(block);block=[]
            block.extend(g)
        if block:blocks.append(block)
        assert sorted(j for b in blocks for j in b)==list(range(len(self.scale)))
        return blocks


def build_bank(x,offset,starts,truth,ids,max_pairs=128,sample_queries=64,seed=731):
    x=sparse.csr_matrix(x);offset=np.asarray(offset);starts=np.asarray(starts,int);truth=np.asarray(truth,int)
    ids=sorted(set(int(i) for i in ids));p=x.shape[1]
    if len(ids)<16 or sample_queries<16:raise ValueError('at least sixteen training queries for contrast stability required')
    if max_pairs<0:raise ValueError('nonnegative pair limit required')
    if not ids or min(ids)<0 or max(ids)>=len(starts) or len(offset)!=x.shape[0] or truth.shape!=starts.shape:
        raise ValueError('aligned training queries and measured feature rows required')
    rng=np.random.default_rng(seed)
    chosen=sorted(rng.choice(ids,min(sample_queries,len(ids)),replace=False).tolist())
    ends=np.r_[starts[1:],len(offset)];rows=[];weights=[];means=[];grad=np.zeros(p);sizes=[]
    for i in chosen:
        lo,hi=starts[i],ends[i]
        if not lo<=truth[i]<hi:raise ValueError('available answer required for training-only block priority')
        block=x[lo:hi];scores=offset[lo:hi]
        if not np.isfinite(scores).all() or not np.isfinite(block.data).all():raise ValueError('finite training bank measurements required')
        prob=softmax(scores);mean=np.asarray(block.T@prob).ravel()
        means.append(mean);grad+=mean-x[truth[i]].toarray().ravel();sizes.append(hi-lo)
        rows.extend(range(lo,hi));weights.extend(prob)
    measured=x[rows].tocsc();weights=np.array(weights);means=np.array(means);q=len(chosen)
    variance=np.maximum(0,np.asarray(measured.power(2).T@weights).ravel()/q-np.mean(means**2,axis=0))
    scale=np.where(variance>1e-20,np.sqrt(variance),1.)
    # A bounded random projection discovers candidates globally, before blocks exist.
    noise=rng.normal(size=(len(rows),32))*np.sqrt(weights[:,None]/q)
    local_starts=np.r_[0,np.cumsum(sizes)[:-1]]
    sketch=np.asarray(measured.T@noise)-means.T@np.add.reduceat(noise,local_starts)
    norms=np.linalg.norm(sketch,axis=1);active=np.flatnonzero(norms>1e-12)
    candidates=set()
    if len(active)>1:
        unit=sketch[active]/norms[active,None];tree=cKDTree(np.vstack([unit,-unit]))
        _,near=tree.query(unit,k=min(5,2*len(active)))
        for a,neighbors in zip(active,near):
            for neighbor in np.atleast_1d(neighbors):
                b=int(active[neighbor%len(active)])
                if a!=b:candidates.add(tuple(sorted((int(a),b))))
    # Verification cap limits discovery work, never feature availability.
    candidates=sorted(candidates,key=lambda g:(-abs(float(sketch[g[0]]@sketch[g[1]]/(norms[g[0]]*norms[g[1]]))),g))[:max(16,4*max_pairs)]
    halves=np.repeat(np.arange(q)%2,sizes);verified=[]
    for a,b in candidates:
        ab=np.asarray(measured[:,a].multiply(measured[:,b]).toarray()).ravel()
        aa=measured[:,a].toarray().ravel()**2;bb=measured[:,b].toarray().ravel()**2
        correlations=[]
        for part in [None,0,1]:
            mask=np.ones(q,dtype=bool) if part is None else np.arange(q)%2==part
            w=weights if part is None else weights*(halves==part)
            count=mask.sum();cov=ab@w/count-np.mean(means[mask,a]*means[mask,b])
            va=max(0,aa@w/count-np.mean(means[mask,a]**2));vb=max(0,bb@w/count-np.mean(means[mask,b]**2))
            correlations.append(float(np.clip(cov/np.sqrt(va*vb),-1,1)) if va*vb>1e-24 else 0.)
        if min(abs(v) for v in correlations)>=.5 and all(np.sign(v)==np.sign(correlations[0]) for v in correlations):
            verified.append(dict(columns=[a,b],sign=int(np.sign(correlations[0])),correlations=correlations))
    used=set();pairs=[];priority=np.abs(grad/q/scale)
    for pair in sorted(verified,key=lambda v:(-min(abs(c) for c in v['correlations']),v['columns'])):
        a,b=pair['columns']
        if a in used or b in used or len(pairs)>=max_pairs:continue
        used.update([a,b]);pairs.append(pair)
        ga,gb=grad[[a,b]]/q/scale[[a,b]];s=pair['sign']
        priority[a]=abs(ga+s*gb)/np.sqrt(2);priority[b]=abs(ga-s*gb)/np.sqrt(2)
    return ContrastBank(scale,pairs,priority,tuple(range(p)),chosen)
