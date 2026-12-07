"""Molecule-weighted ranking evaluation on already canonicalized identity keys.

SMILES conversion must use the official pinned chemistry stack; this module
deliberately does not silently substitute a different RDKit version.
"""
import hashlib
import numpy as np

def _same_ids(truth, predictions):
    if not truth:raise ValueError('empty evaluation cohort')
    if set(truth)!=set(predictions):raise ValueError('molecule identifiers must match exactly')

def molecule_scores(truth, predictions):
    _same_ids(truth,predictions)
    scores={}
    for molecule,answer in truth.items():
        guesses=predictions[molecule]
        if isinstance(guesses,str):raise ValueError('predictions must be ranked lists of canonical keys')
        rank=next((i for i,key in enumerate(guesses[:25],1) if key==answer),None)
        scores[molecule]=0. if rank is None else 1./rank
    return scores

def assign_split(identity, seed=628431):
    if not isinstance(identity,str) or not identity:raise ValueError('canonical molecule identity required')
    bucket=int.from_bytes(hashlib.sha256(f'{seed}:{identity}'.encode()).digest()[:8],'big')%100
    return 'train' if bucket<60 else 'validation' if bucket<80 else 'test'

def assert_disjoint(roles):
    seen=set()
    for name,identities in roles.items():
        current=set(identities)
        if seen & current:raise ValueError(f'molecule overlap involving {name}')
        seen.update(current)

def assert_no_spectrum_overlap(reference, queries):
    if set(reference)&set(queries):raise ValueError('exact spectrum overlap between reference and query')

def candidate_recall(truth, candidates):
    _same_ids(truth,candidates)
    return sum(answer in candidates[m] for m,answer in truth.items())/len(truth)

def paired_interval(first, second, seed=628431, draws=2000):
    _same_ids(first,second)
    keys=sorted(first);delta=np.array([first[k]-second[k] for k in keys],dtype=float)
    if not np.isfinite(delta).all():raise ValueError('finite molecule scores required')
    if draws<100:raise ValueError('at least 100 bootstrap draws required')
    rng=np.random.default_rng(seed)
    samples=np.array([rng.choice(delta,len(delta),replace=True).mean() for _ in range(draws)])
    return {'difference':float(delta.mean()),'interval':np.quantile(samples,[.025,.975]).tolist(),'molecules':len(keys),'draws':draws,'seed':seed}
