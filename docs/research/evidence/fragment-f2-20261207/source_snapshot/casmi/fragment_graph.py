"""One/two-cut provenance, exact legacy matching and conservative ancestry.

Mass tables alone never establish atom or cut provenance. Upstream numerical
constants and preprocessing are injected from the pinned baseline package.
"""
from dataclasses import dataclass, asdict
from itertools import combinations
from collections import Counter
import hashlib
import json
import numpy as np
from .fragment_score import Graph, Node


class Refusal(ValueError): pass


@dataclass(frozen=True)
class Fragment:
    atoms: tuple
    cuts: tuple
    composition: tuple
    mass: float
    rounded: float


def enumerate_fragments(smiles,chem,frag,max_out=200000):
    mol=chem._rdkit()['Chem'].MolFromSmiles(smiles)
    raw=frag.mol_graph(smiles)
    if raw is None or mol is None:raise Refusal('unsupported_candidate_structure')
    weights,bonds=raw; n=len(weights)
    if not n:raise Refusal('empty_candidate_structure')
    components=np.empty(n,np.int32); output=[]
    def add(atoms,cuts):
        if len(output)>=max_out:raise Refusal('fragment_enumeration_limit')
        composition=Counter();mass=0.
        for i in atoms:
            a=mol.GetAtomWithIdx(i);composition[a.GetSymbol()]+=1
            composition['H']+=a.GetTotalNumHs();mass+=float(weights[i])
        rounded=float(np.floor(mass*1000+.5)/1000) if len(bonds) else mass
        output.append(Fragment(tuple(atoms),tuple(cuts),tuple(sorted(composition.items())),mass,rounded))
    add(range(n),())
    for a in range(len(bonds)):
        for cuts in [(a,)]+[(a,b) for b in range(a+1,len(bonds))]:
            nc=frag._components(n,bonds,cuts[0],cuts[1] if len(cuts)==2 else -1,components)
            if nc>1:
                for c in range(nc):add(np.flatnonzero(components==c).tolist(),cuts)
    return tuple(output),tuple(tuple(map(int,b)) for b in bonds)


def unique_masses(fragments,dtype=np.float64):
    return np.asarray(sorted({f.rounded for f in fragments}),dtype=dtype)


def match_mask(masses,mz,deltas,h_mass):
    """Independent binary-search implementation of the frozen match rule."""
    masses=np.asarray(masses);mz=np.asarray(mz,dtype=float)
    mask=np.zeros(len(mz),bool)
    tolerance=np.maximum(.01,15e-6*mz)
    for delta in deltas:
        for shift in range(-2,3):
            targets=mz-delta-shift*h_mass
            ix=np.searchsorted(masses,targets)
            for offset in (0,-1):
                j=ix+offset;valid=(j>=0)&(j<len(masses))
                mask[valid]|=np.abs(masses[j[valid]]-targets[valid])<=tolerance[valid]
    return mask


def coverage(masses,peaks,frag):
    values=[];masks=[]
    for mz,intensity,adduct in peaks:
        w=np.sqrt(np.asarray(intensity,dtype=np.float64))
        mask=match_mask(masses,mz,frag.ion_deltas(adduct),frag.H_MASS);masks.append(mask)
        if len(mz) and w.sum()>0:values.append(float(w[mask].sum()/w.sum()))
    return float(np.float32(np.mean(values))) if values else 0.,masks


def valid_loss(parent,child,parent_shift,child_shift,bonds,h_mass):
    if not set(child.atoms)<set(parent.atoms):return False
    added=set(child.cuts)-set(parent.cuts)
    if not set(parent.cuts)<set(child.cuts) or len(added)!=1:return False
    a,b=bonds[next(iter(added))]
    if a not in parent.atoms or b not in parent.atoms:return False
    pc=dict(parent.composition);cc=dict(child.composition)
    pc['H']=pc.get('H',0)+parent_shift;cc['H']=cc.get('H',0)+child_shift
    if any(cc.get(el,0)<0 or pc.get(el,0)-cc.get(el,0)<0 for el in pc.keys()|cc.keys()):return False
    return parent.mass+parent_shift*h_mass > child.mass+child_shift*h_mass


def build_graph(fragments,bonds,mz,intensity,adduct,chem,frag,*,max_nodes=2048,max_edges=16384,source_id=''):
    if adduct not in ('[M+H]+','[M-H]-'):raise Refusal('unsupported_relation_adduct')
    mz=np.asarray(mz,dtype=float);intensity=np.asarray(intensity,dtype=float)
    if len(mz)!=len(intensity) or len(mz)>160 or not np.isfinite(mz).all() or not np.isfinite(intensity).all() or np.any(mz<=0) or np.any(intensity<0):
        raise Refusal('invalid_peak_data')
    w=np.sqrt(intensity)
    if not len(w) or w.sum()<=0:raise Refusal('no_usable_peaks')
    w/=w.sum();delta=chem.PROTON if adduct=='[M+H]+' else -chem.PROTON
    tolerance=np.maximum(.01,15e-6*mz);records=[]
    # Matching masses retain the cached float32 representation. Provenance and
    # loss accounting retain unrounded float64 mass and elemental composition.
    for fi,f in enumerate(fragments):
        matching=float(np.float32(f.rounded))
        for shift in range(-2,3):
            targets=mz-delta-shift*frag.H_MASS
            errors=targets-matching
            for peak in np.flatnonzero(np.abs(errors)<=tolerance):
                if len(records)>=max_nodes:raise Refusal('explanation_node_limit')
                # Retain every legacy mass match. Impossible H bookkeeping
                # refuses ancestry support, not the original coverage match.
                root=(not f.cuts and shift==0) or (len(f.cuts)==1 and valid_loss(fragments[0],f,0,shift,bonds,frag.H_MASS))
                records.append(dict(id=f'{int(peak):03d}:{fi:06d}:{shift+2}',peak=int(peak),fragment=fi,shift=shift,
                                    rho=float(errors[peak]/tolerance[peak]),root=root))
    records.sort(key=lambda r:r['id']); nodes=[];edge_count=0
    by_cut={}
    for p in records:by_cut.setdefault(fragments[p['fragment']].cuts,[]).append(p)
    for r in records:
        f=fragments[r['fragment']];parents=[]
        parent_cuts=[tuple(c for c in f.cuts if c!=drop) for drop in f.cuts]
        for cuts in parent_cuts:
            for p in by_cut.get(cuts,[]):
                if p['peak']==r['peak']:continue
                if mz[p['peak']]+tolerance[p['peak']]<mz[r['peak']]-tolerance[r['peak']]:continue
                if valid_loss(fragments[p['fragment']],f,p['shift'],r['shift'],bonds,frag.H_MASS):parents.append(p['id'])
        parents=tuple(sorted(set(parents)));edge_count+=len(parents)
        if edge_count>max_edges:raise Refusal('relation_edge_limit')
        nodes.append(Node(r['id'],r['peak'],r['rho'],r['root'],parents))
    provenance=dict(source=source_id,adduct=adduct,mz=mz.tolist(),fragments=[asdict(f) for f in fragments],bonds=bonds)
    digest=hashlib.sha256(json.dumps(provenance,sort_keys=True).encode()).hexdigest()
    return Graph(tuple(w),tuple(nodes),digest),records


def require_opened(allowed,fresh,requested):
    if set(requested)&set(fresh):raise Refusal('sealed holdout identity requested before measurement loading')
    if not set(requested)<=set(allowed):raise Refusal('identity outside opened cohort')


def common_usable(statuses):
    """One spectrum mask for every candidate; no method-specific rescue."""
    return [all(row[i]=='ok' for row in statuses) for i in range(len(statuses[0]))] if statuses else []


def baseline_rows(frame):
    """Frozen encoder/coverage view rule: source order, eight per ion mode."""
    return frame.sort_values('row_id').groupby('ionization_mode',sort=True).head(8).to_dict('records')
