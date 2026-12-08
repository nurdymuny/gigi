"""Index matching masses once per candidate; preserve frozen graph bytes."""
import hashlib,json
from dataclasses import asdict
from functools import cached_property
import numpy as np
from .fragment_score import Graph,Node
from .fragment_graph import Refusal,valid_loss


class IndexedGraph(Graph):
    """Memoize the hash of an immutable graph; serialization is unchanged."""
    @cached_property
    def digest(self):
        return super().digest


def precursor_consistent(masses,observed):
    return bool(np.isfinite(observed) and observed>0 and np.all(np.abs(np.asarray(masses)-observed)/observed*1e6<=10))


def invalidate_spectrum(graphs,common,si,ci):
    common[si]=False
    for prior in range(ci+1):graphs[prior][si]=None


class Prepared:
    def __init__(self,fragments,bonds,frag):
        self.fragments=fragments;self.bonds=bonds
        self.fragment_json=json.dumps([asdict(f) for f in fragments],sort_keys=True)
        self.bonds_json=json.dumps(bonds,sort_keys=True)
        lookup={}
        for i,f in enumerate(fragments):lookup.setdefault(float(np.float32(f.rounded)),[]).append(i)
        self.masses=np.array(sorted(lookup));self.ids=[lookup[m] for m in self.masses]
        self.roots={(i,s):(not f.cuts and s==0) or (len(f.cuts)==1 and valid_loss(fragments[0],f,0,s,bonds,frag.H_MASS))
                    for i,f in enumerate(fragments) for s in range(-2,3)}


def build_indexed(prepared,mz,intensity,adduct,chem,frag,*,max_nodes=2048,max_edges=16384,source_id=''):
    if adduct not in ('[M+H]+','[M-H]-'):raise Refusal('unsupported_relation_adduct')
    mz=np.asarray(mz,dtype=float);intensity=np.asarray(intensity,dtype=float)
    if len(mz)!=len(intensity) or len(mz)>160 or not np.isfinite(mz).all() or not np.isfinite(intensity).all() or np.any(mz<=0) or np.any(intensity<0):raise Refusal('invalid_peak_data')
    w=np.sqrt(intensity)
    if not len(w) or w.sum()<=0:raise Refusal('no_usable_peaks')
    w/=w.sum();delta=chem.PROTON if adduct=='[M+H]+' else -chem.PROTON
    tolerance=np.maximum(.01,15e-6*mz);records=[];masses=prepared.masses
    # Inclusive mass-window indexing, followed by the original subtraction test.
    for shift in range(-2,3):
        targets=mz-delta-shift*frag.H_MASS
        left=np.searchsorted(masses,targets-tolerance,side='left')
        right=np.searchsorted(masses,targets+tolerance,side='right')
        for peak in range(len(mz)):
            # One neighbour on each side protects inclusive floating boundaries.
            for j in range(max(0,int(left[peak])-1),min(len(masses),int(right[peak])+1)):
                error=targets[peak]-masses[j]
                if abs(error)>tolerance[peak]:continue
                for fi in prepared.ids[j]:
                    if len(records)>=max_nodes:raise Refusal('explanation_node_limit')
                    records.append(dict(id=f'{peak:03d}:{fi:06d}:{shift+2}',peak=peak,fragment=fi,shift=shift,
                                        rho=float(error/tolerance[peak]),root=prepared.roots[fi,shift]))
    records.sort(key=lambda r:r['id']);by_cut={};fs=prepared.fragments;nodes=[];edges=0
    for r in records:by_cut.setdefault(fs[r['fragment']].cuts,[]).append(r)
    for r in records:
        f=fs[r['fragment']];parents=[]
        for drop in f.cuts:
            cuts=tuple(c for c in f.cuts if c!=drop)
            for p in by_cut.get(cuts,[]):
                if p['peak']==r['peak']:continue
                if mz[p['peak']]+tolerance[p['peak']]<mz[r['peak']]-tolerance[r['peak']]:continue
                if valid_loss(fs[p['fragment']],f,p['shift'],r['shift'],prepared.bonds,frag.H_MASS):parents.append(p['id'])
        parents=tuple(sorted(set(parents)));edges+=len(parents)
        if edges>max_edges:raise Refusal('relation_edge_limit')
        nodes.append(Node(r['id'],r['peak'],r['rho'],r['root'],parents))
    payload='{"adduct": '+json.dumps(adduct)+', "bonds": '+prepared.bonds_json+', "fragments": '+prepared.fragment_json+', "mz": '+json.dumps(mz.tolist())+', "source": '+json.dumps(source_id)+'}'
    return IndexedGraph(tuple(w),tuple(nodes),hashlib.sha256(payload.encode()).hexdigest()),records
