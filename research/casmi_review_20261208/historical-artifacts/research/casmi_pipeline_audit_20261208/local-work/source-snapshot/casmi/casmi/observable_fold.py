"""Exact observable-preserving quotients. Similarity alone never certifies a fold."""
from dataclasses import dataclass
from numbers import Integral
import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from .bit_fit import Training


@dataclass
class Quotient:
    x: object
    baseline: np.ndarray
    starts: np.ndarray
    truth: np.ndarray
    multiplicity: np.ndarray
    inverse: np.ndarray
    original_lengths: np.ndarray

    def lift(self, values):
        return np.asarray(values)[self.inverse]


def quotient_rows(x, baseline, starts, truth=None):
    value = x.toarray() if sparse.issparse(x) else np.asarray(x, float)
    baseline=np.asarray(baseline,float); starts=np.asarray(starts,int)
    truth=None if truth is None else np.asarray(truth,int)
    if value.ndim!=2 or len(value)!=len(baseline) or not np.isfinite(value).all() or not np.isfinite(baseline).all():
        raise ValueError('finite aligned coordinates and offsets required')
    ends=np.r_[starts[1:],len(value)]
    if not len(starts) or starts[0]!=0 or np.any(ends<=starts) or (truth is not None and (len(starts)!=len(truth) or np.any(truth<starts) or np.any(truth>=ends))):
        raise ValueError('nonempty groups and their individual positive rows required')
    representatives=[]; offsets=[]; counts=[]; inverse=[]; qstarts=[]; qtruth=[]
    for group_index,(lo,hi) in enumerate(zip(starts,ends)):
        positive=None if truth is None else truth[group_index]
        qstarts.append(len(representatives)); lookup={}
        for row in range(lo,hi):
            key = (value[row].tobytes(), baseline[row].tobytes())
            if key not in lookup:
                lookup[key]=len(representatives)
                representatives.append(value[row].copy()); offsets.append(baseline[row]); counts.append(0)
            group=lookup[key]; counts[group]+=1; inverse.append(group)
            if row==positive:
                qtruth.append(group)
    q=Quotient(sparse.csr_matrix(np.array(representatives)),np.array(offsets),np.array(qstarts),np.array(qtruth),
               np.array(counts),np.array(inverse),ends-starts)
    # This is an equality certificate, not an approximate-clustering score.
    np.testing.assert_array_equal(q.x.toarray()[q.inverse],value)
    np.testing.assert_array_equal(q.baseline[q.inverse],baseline)
    return q


def prediction_quotient(data,matrix):
    return quotient_rows(matrix,data.baseline,data.starts[:-1][data.lengths>0])


def predict_quotient(model,q):
    return q.lift(model['beta']*q.baseline+q.x@(model['coefficients']/model['scale']))


def quotient_value_gradient(theta,x,offset,starts,truth,penalty,multiplicity):
    scores=offset+x@theta
    weighted_scores = scores + np.log(multiplicity)
    lengths=np.diff(np.r_[starts,len(scores)])
    maxima=np.maximum.reduceat(weighted_scores,starts)
    exp=np.exp(weighted_scores-np.repeat(maxima,lengths))
    sums=np.add.reduceat(exp,starts)
    # Numerator refers to one original candidate, not to every member of its cell.
    loss=np.mean(maxima+np.log(sums)-scores[truth])+.5*penalty*np.dot(theta,theta)
    error=exp/np.repeat(sums,lengths); error[truth]-=1.; error/=len(starts)
    return float(loss),np.asarray(x.T@error).ravel()+penalty*theta


def prepare_quotient_training(data,matrix,ids):
    ids=[int(i) for i in ids if data.groups[i]['key'] in data.groups[i]['candidates']]
    lengths=data.lengths[ids]; starts=np.r_[0,np.cumsum(lengths)[:-1]]
    rows=data.rows(ids)
    truth=np.array([start+data.groups[i]['candidates'].index(data.groups[i]['key']) for start,i in zip(starts,ids)])
    q=quotient_rows(matrix[rows],data.baseline[rows],starts,truth)
    group_sizes=np.diff(np.r_[q.starts,len(q.baseline)])
    weights=q.multiplicity/np.repeat(len(ids)*q.original_lengths,group_sizes)
    scale=np.maximum(np.sqrt(np.asarray(q.x.power(2).T@weights).ravel()),1e-6)
    x=q.x.multiply(1./scale).tocsr()
    calibration=minimize(quotient_value_gradient,np.ones(1),
                         args=(sparse.csr_matrix(q.baseline[:,None]),np.zeros(len(q.baseline)),q.starts,q.truth,0.,q.multiplicity),
                         jac=True,method='L-BFGS-B',bounds=[(.01,100.)],options=dict(maxiter=1000,ftol=1e-12,gtol=1e-8))
    if not calibration.success:
        raise ValueError('quotient baseline calibration did not converge')
    beta=float(calibration.x[0])
    return Training(x,beta*q.baseline,q.starts,q.truth,scale,beta,ids),q


def fit_quotient_correction(prepared,penalty):
    training,q=prepared
    result=minimize(quotient_value_gradient,np.zeros(training.x.shape[1]),
                    args=(training.x,training.offset,training.starts,training.truth,penalty,q.multiplicity),
                    method='L-BFGS-B',jac=True,options=dict(maxiter=1000,ftol=1e-10,gtol=1e-6))
    if not result.success:
        raise ValueError('quotient correction did not converge: '+str(result.message))
    return dict(coefficients=result.x,scale=training.scale,beta=training.beta,penalty=penalty,
                objective=float(result.fun),iterations=int(result.nit),gradient_max=float(np.max(np.abs(result.jac))),
                quotient_rows=len(q.baseline),original_rows=len(q.inverse),
                certificate='exact rows and baseline; multiplicity retained; individual-answer numerator')


def certify_walks(adjacency,cells,observable):
    a=np.asarray(adjacency,dtype=object); c=np.asarray(observable,dtype=object)
    n=len(a)
    if a.shape!=(n,n) or c.shape!=(n,) or not all(isinstance(v,Integral) and v>=0 for v in a.flat):
        raise ValueError('exact nonnegative integer adjacency and aligned observable required')
    if sorted(v for cell in cells for v in cell)!=list(range(n)) or any(not cell for cell in cells):
        raise ValueError('cells must partition the original nodes')
    p=np.zeros((n,len(cells)),dtype=object)
    for j,cell in enumerate(cells):
        p[cell,j]=1
    ap=a@p
    b=np.array([ap[cell[0]] for cell in cells],dtype=object)
    if not np.array_equal(ap,p@b):
        raise ValueError('partition is not equitable: onward choices differ')
    reduced=np.array([c[cell[0]] for cell in cells],dtype=object)
    if not np.array_equal(c,p@reduced):
        raise ValueError('requested measurement distinguishes members of a cell')
    return p,b,reduced
