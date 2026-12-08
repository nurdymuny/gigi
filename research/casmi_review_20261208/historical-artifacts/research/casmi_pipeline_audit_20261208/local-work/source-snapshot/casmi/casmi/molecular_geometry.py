"""Frozen-encoder metric construction and shared ranking search.

A low-rank PSD Mahalanobis head, not a claim of full-rank Riemannian geometry.
Alignment and the metric use only allowed training molecules. Repeated spectra
estimate within-identity variation; hard negatives define identity separation.
"""
import hashlib
from itertools import combinations
import numpy as np
from scipy.linalg import eigh
from .rank_certified import RankProblem,rank_search


def array_sha(x):
    x=np.ascontiguousarray(x,dtype=np.float64)
    return hashlib.sha256(str(x.shape).encode()+x.tobytes()).hexdigest()


def fixed_metric(width,dimensions):
    if not 1<=dimensions<=width:raise ValueError('valid head dimensions required')
    return dict(head=np.eye(width,dimensions),bias=np.zeros(width),kind='fixed')


def learn_metric(positive,negatives,within,dimensions,ridge=.01):
    positive=np.asarray(positive,float);within=np.asarray(within,float)
    if positive.ndim!=2 or len(positive)<2:raise ValueError('two measured training matches required')
    n,d=positive.shape
    if not 1<=dimensions<=d or within.shape!=(d,d) or len(negatives)!=n or not np.isfinite(ridge) or ridge<=0:
        raise ValueError('aligned positive, negative and view geometry required')
    if not np.isfinite(positive).all() or not np.isfinite(within).all():raise ValueError('finite geometry required')
    if not np.allclose(within,within.T,atol=1e-10) or np.linalg.eigvalsh(within).min() < -1e-8:
        raise ValueError('view covariance must be positive semidefinite')
    bias=positive.mean(axis=0)
    residual=positive-bias
    p=residual.T@residual/n
    a=np.zeros((d,d))
    for negative in negatives:
        negative=np.asarray(negative,float)
        if negative.ndim!=2 or negative.shape[1]!=d or not len(negative) or not np.isfinite(negative).all():
            raise ValueError('finite measured hard negatives required for each training query')
        shifted=negative-bias
        a+=shifted.T@shifted/len(shifted)/n
    c=p+within
    ridge_scale=max(float(np.trace(c)/d),1e-8)
    c=c+ridge*ridge_scale*np.eye(d)
    values,vectors=eigh((a+a.T)/2,(c+c.T)/2)
    order=np.argsort(values,kind='stable')[::-1][:dimensions]
    head=vectors[:,order].copy()
    # Resolve eigenvector sign for reproducible coordinates; energies ignore sign.
    for j in range(dimensions):
        if head[np.argmax(abs(head[:,j])),j]<0:head[:,j]*=-1
    head*=np.sqrt(dimensions)/np.linalg.norm(head)
    if not np.isfinite(head).all():raise ValueError('finite learned head required')
    return dict(head=head,bias=bias,kind='learned',eigenvalues=values[order],
                positive_covariance=p,negative_scatter=a,view_covariance=within,
                regularized_covariance=c,ridge=ridge,ridge_scale=ridge_scale)


def fit_geometry(data,ids,offset,dimensions=8,hard_negatives=8,ridge=.01):
    ids=list(ids)
    if len(ids)<2 or len(set(ids))!=len(ids) or min(ids)<0 or max(ids)>=len(data['query']):
        raise ValueError('unique measured training identities required')
    if hard_negatives<1:raise ValueError('positive hard-negative count required')
    d=data['query'].shape[1];positive=[];negatives=[];within=np.zeros((d,d));multi=0;used=[];negative_rows=[]
    for i in ids:
        if 'measured' in data and not data['measured'][i]:continue
        lo,hi=data['starts'][i:i+2];answer=int(data['truth'][i])
        if answer<0 or hi-lo<2:continue
        if answer>=hi-lo:raise ValueError('training answer index out of range')
        scores=np.asarray(offset[lo:hi])
        if not np.isfinite(scores).all():raise ValueError('finite training baseline required')
        choices=[j for j in np.argsort(-scores,kind='stable') if j!=answer][:hard_negatives]
        candidates=data['candidates'][lo:hi];q=data['query'][i]
        positive.append(candidates[answer]-q);negatives.append(candidates[choices]-q)
        vlo,vhi=data['view_starts'][i:i+2];views=data['views'][vlo:vhi]
        if not len(views) or not np.isfinite(views).all():raise ValueError('finite measured spectrum views required')
        if len(views)>1:
            centered=views-views.mean(axis=0)
            within+=centered.T@centered/len(views);multi+=1
        used.append(i);negative_rows.append((lo+np.array(choices)).tolist())
    if multi:within/=multi
    model=learn_metric(np.array(positive),negatives,within,dimensions,ridge)
    model.update(training_ids=used,training_keys=[data['keys'][i] for i in used],
                 multiview_training_queries=multi,negative_rows=negative_rows,hard_negatives=hard_negatives)
    return model


def distance_blocks(candidates,query,views,model):
    candidates=np.asarray(candidates,float);query=np.asarray(query,float);views=np.asarray(views,float)
    head=np.asarray(model['head']);bias=np.asarray(model['bias'])
    if candidates.ndim!=2 or query.shape!=(head.shape[0],) or candidates.shape[1]!=len(query) or views.ndim!=2 or views.shape[1]!=len(query) or not len(views):
        raise ValueError('aligned measured query/candidate/view coordinates required')
    if not all(np.isfinite(v).all() for v in [candidates,query,views,head,bias]):raise ValueError('finite geometry required')
    delta=(candidates-query-bias)@head
    energy=-(delta**2)
    projected=views@head
    variance=np.mean((projected-projected.mean(axis=0))**2,axis=0)
    # Preserve the mean-evidence block; reliability is a separate contextual block.
    contextual=energy/(1.+variance)
    return np.column_stack([energy,contextual])


def materialize(data,model,ids):
    width=2*np.asarray(model['head']).shape[1]
    result=np.full((len(data['candidates']),width),np.nan)
    for i in ids:
        lo,hi=data['starts'][i:i+2];vlo,vhi=data['view_starts'][i:i+2]
        if hi==lo:continue
        if 'measured' in data and not data['measured'][i]:
            result[lo:hi]=0.;continue
        block=distance_blocks(data['candidates'][lo:hi],data['query'][i],data['views'][vlo:vhi],model)
        # Common per-query shifts do not affect ranking; remove them for stability.
        result[lo:hi]=block-block.mean(axis=0)
    return result


def scale_features(features,data,ids):
    scale=np.sqrt(sum(np.mean(features[data['starts'][i]:data['starts'][i+1]]**2,axis=0) for i in ids)/len(ids))
    return np.maximum(scale,1e-6)


def shared_search(x,offset,starts,truth,penalty,methods=('forward','forward_swap','v2','dense'),budget=2,max_fits=256):
    x=np.array(x,dtype=float,copy=True);x.setflags(write=False)
    result={'input_sha256':array_sha(x)}
    for method in methods:
        p=RankProblem(x,offset,starts,truth,penalty,max_fits=max_fits)
        if method=='dense':
            fit=p.fit(range(x.shape[1]));work=p.work.copy();complete=True;notes=[]
        else:
            groups=[]
            if method=='v2':
                _,g,h=p.evaluate(np.zeros(x.shape[1]))
                def gain(pair):
                    indices=list(pair);v=g[indices]
                    return float(v@np.linalg.solve(h[np.ix_(indices,indices)],v))
                groups=sorted(combinations(range(x.shape[1]),2),key=lambda pair:(-gain(pair),pair))[:8]
            answer=rank_search(p,budget,method,groups=groups)
            fit=answer.fit;work=answer.work;complete=answer.complete;notes=answer.notes
        gap=0.
        if fit.support:
            _,gradient=p.evaluate(fit.coefficients,fit.support,False);gap=float(gradient@gradient/(2*penalty))
            if gap>1e-10:raise ValueError('selected support stationarity not verified')
        result[method]=dict(fit=fit,work=work,complete=complete,notes=notes,gap_bound=gap,
                            geometry_sha256=array_sha(p.x))
    if 'forward' in result and 'v2' in result:
        if result['v2']['fit'].loss>result['forward']['fit'].loss+1e-10:raise ValueError('greedy safeguard violated')
    return result
