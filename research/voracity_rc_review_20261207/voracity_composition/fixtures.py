from dataclasses import dataclass
import numpy as np
from algorithm import Problem
FAMILIES=('hidden_pair','weak_difference','triple','orthogonal','random','below_threshold','missing_mechanism')
@dataclass
class Case:
    name:str; family:str; seed:int; problem:Problem; clean:np.ndarray; truth:tuple; coefficients:np.ndarray

def make_case(family,seed):
    rng=np.random.default_rng(seed); n,p=64,18; axes=np.eye(n); e0,e1,e2,e3=axes[:4]; epsilon=.12; budget=2
    dictionary=axes[4:4+p].T.copy(); coefficients=np.zeros(p); omitted=np.zeros(n)
    if family in ('hidden_pair','weak_difference','below_threshold','missing_mechanism'):
        if family=='below_threshold': epsilon=.5
        a=(e0+epsilon*e1)/np.sqrt(1+epsilon**2); b=(e0-epsilon*e1)/np.sqrt(1+epsilon**2)
        dictionary[:,:3]=np.stack([a,b,.8*e1+.6*e2],axis=1)
        amplitude=.08 if family=='weak_difference' else 1.
        coefficients[0]=amplitude*np.sqrt(1+epsilon**2)/(2*epsilon); coefficients[1]=-coefficients[0]
        if family=='weak_difference': dictionary[:,3]=e3;coefficients[3]=1.;budget=3
        if family=='missing_mechanism': omitted=.1*axes[-1]
    elif family=='triple':
        atoms=[e0+epsilon*e1,e0+epsilon*e2,e0-epsilon*(e1+e2)]; lengths=np.array([np.linalg.norm(a) for a in atoms])
        dictionary[:,:3]=np.stack([a/l for a,l in zip(atoms,lengths)],axis=1)
        coefficients[:3]=np.array([1.,1.,-2.])*lengths/(3*epsilon*np.sqrt(2));dictionary[:,3]=.8*(e1+e2)/np.sqrt(2)+.6*e3;budget=3
    elif family=='orthogonal': coefficients[[0,1]]=[1.,.4]
    elif family=='random':
        dictionary=rng.normal(size=(n,p));dictionary/=np.linalg.norm(dictionary,axis=0);coefficients[[0,1]]=[1.,-.4]
    else: raise ValueError(family)
    rotation,_=np.linalg.qr(rng.normal(size=(n,n))); dictionary=rotation@dictionary;clean=dictionary@coefficients+rotation@omitted
    noise=rng.normal(size=n); noise*=(.02 if seed%2 else 0.)*np.linalg.norm(clean)/np.linalg.norm(noise)
    permutation=rng.permutation(p);dictionary,coefficients=dictionary[:,permutation],coefficients[permutation]
    return Case(f'{family}_{seed}',family,seed,Problem(dictionary,clean+noise,budget,float(np.linalg.norm(noise))),clean,tuple(np.flatnonzero(coefficients)),coefficients)
def cohort():return [make_case(f,s) for f in FAMILIES for s in range(1000,1020)]

def two_case(eps=.12,eps2=None,seed=None,family='two_pairs',amp=1.,shared=0.,noise=0.,tilt=0.,p=6):
    eps2=eps if eps2 is None else eps2; n=max(12,p+3) if seed is not None else 6; e=np.eye(n)
    a,b=e[0]+eps*e[1],e[0]-eps*e[1]; aa,bb=e[3]+eps2*e[4]+tilt*e[0],e[3]-eps2*e[4]+tilt*e[0]
    d=np.column_stack([a,b,.8*e[1]+.6*e[2],aa,bb,.8*e[4]+.6*e[5],*e[6:p]])
    d=d/np.linalg.norm(d,axis=0);c=np.zeros(p);c[:2]=np.array([(shared+1/eps)/2,(shared-1/eps)/2])*np.sqrt(1+eps**2);c[3:5]=np.array([1,-1])*amp*np.sqrt(1+eps2**2+tilt**2)/(2*eps2);clean=d@c
    if seed is not None:
        rng=np.random.default_rng(seed);q,_=np.linalg.qr(rng.normal(size=(n,n)));d=q@d;clean=q@clean;perm=rng.permutation(p);d=d[:,perm];c=c[perm];v=rng.normal(size=n);v*=noise*np.linalg.norm(clean)/np.linalg.norm(v)
    else:v=np.zeros(n)
    return Case(f'{family}_{seed}',family,-1 if seed is None else seed,Problem(d,clean+v,4,float(np.linalg.norm(v))),clean,tuple(np.flatnonzero(c)),c)
def new_cases():
    return [two_case(seed=s,family=f,noise=.02 if s%2 else 0.,p=12,**kw) for s in range(2000,2010) for f,kw in [('two_pairs',{}),('unequal_pairs',dict(amp=.12)),('below_threshold_pair',dict(eps2=.5)),('shared_mode',dict(shared=2.)),('nonorthogonal_groups',dict(tilt=.6)),('near_collinear',dict(eps=1e-6)),('very_weak_direction',dict(eps=1e-10))]]
