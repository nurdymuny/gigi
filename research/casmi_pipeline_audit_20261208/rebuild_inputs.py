"""Explicit opened-only reader, independent of all production admission helpers.

This deliberately reads existing measurements; it does not invent or regenerate
missing spectra. Numerical prediction lives in ranking_reference.py.
"""
from pathlib import Path
from dataclasses import dataclass
import csv
import hashlib
import json
import os
import numpy as np
from scipy import sparse

HERE=Path(__file__).resolve().parent
GIGI=HERE.parents[1]
CASMI=GIGI.parent/'voracity-casmi26'
OLD=GIGI/'research/layered_joint_ranking_20261207'
ENERGY=GIGI/'research/fragment_f3_20261207/energy-v2'
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/bits-v1/development'
RESERVATION='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
ENCODER_BINDING='fa14dc594847e5b6d70561e73ec1f4926367cd6972c95daed9a28a522136faf9'


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def require(value,message):
    if not value:raise ValueError(message)
def checked(path,expected):
    require(sha(path)==expected,'Digest mismatch: '+str(path));return path


@dataclass
class Layout:
    groups:list
    lengths:np.ndarray
    starts:np.ndarray
    baseline:np.ndarray


def admit_identities(groups,fresh,expected):
    require(len(groups)==expected,'Opened cohort count changed')
    require(len({g['key'] for g in groups})==len(groups),'Duplicate query identity')
    require(not fresh&{g['key'] for g in groups},'Reserved identity refused before measurement read')
    require(all(len(g['candidates'])==len(set(g['candidates'])) for g in groups),'Duplicate candidate identity')


def bind_opened_manifest(manifest,frozen):
    for name in ('groups.json','layout.npz','base8.npz'):
        require(manifest['files'].get(name)==frozen.get(name) and name in frozen,
                'Frozen opened-input binding differs: '+name)


def check_certificate_axes(attempted,certified,candidates):
    require(np.shape(attempted)==np.shape(certified)==(int(candidates),),
            'Candidate certificate count differs')


def verify_encoder_binding():
    # Imports audit-only metadata/hash logic; no original numerical modules.
    from upstream_provenance_checks import collect_current_cache_binding,validate_cache_binding
    expected=read(checked(HERE/'upstream_cache_binding_v2.json',ENCODER_BINDING))
    validate_cache_binding(collect_current_cache_binding(),expected)


def project_joint(rich,scalar,mask):
    rich=np.asarray(rich);scalar=np.asarray(scalar);mask=np.asarray(mask)
    require(mask.dtype==np.bool_,'Boolean availability required')
    require(rich.ndim==2 and rich.shape[1]==38 and scalar.shape==mask.shape==(len(rich),),'Feature axes differ')
    require(np.isfinite(rich).all() and np.isfinite(scalar).all(),'Nonfinite input feature')
    return np.column_stack((rich,np.where(mask,scalar,0.)))


def make_mask(old_available,pair_count,attempted,certified):
    require(np.isscalar(pair_count) and np.isfinite(pair_count) and pair_count>=0 and pair_count==int(pair_count),
            'Pair count must be a finite nonnegative integer')
    require(old_available or pair_count==0,'Pairs without original measurements')
    attempted=np.asarray(attempted);certified=np.asarray(certified)
    require(attempted.dtype==certified.dtype==np.bool_,'Explicit candidate booleans required')
    require(attempted.shape==certified.shape and attempted.ndim==1,'Certificate axes differ')
    require(np.all(~certified|attempted),'Unattempted candidate claimed certified')
    if not old_available or pair_count==0:
        require(not attempted.any(),'Ineligible query was solved')
        return False
    require(len(attempted)>0 and attempted[0],'Eligible query requires an attempt')
    count=int(attempted.sum())
    require(np.array_equal(attempted,np.arange(len(attempted))<count),'Attempts are not a prefix')
    failed=np.flatnonzero(attempted&~certified)
    require((len(failed)==0 and attempted.all()) or
            (len(failed)==1 and failed[0]==count-1),'Failure did not stop query attempts')
    return bool(certified.all())


def load():
    inventory=read(HERE/'source-inventory.json')
    for path,digest in inventory['preserved_artifacts'].items():checked(Path(path),digest)
    frozen=read(OLD/'local-work/ranking-v4/ranking-freeze.json')
    reservation=checked(CASMI/'evidence/bit-holdout/reservation.csv',RESERVATION)
    with reservation.open(encoding='utf-8-sig',newline='') as stream:
        fresh={r['official_key'] for r in csv.DictReader(stream)}
    manifest=read(CACHE/'manifest.json')
    bind_opened_manifest(manifest,frozen['inputs']['old_inputs']['opened_inputs'])
    groups=read(checked(CACHE/'groups.json',manifest['files']['groups.json']))
    admit_identities(groups,fresh,1280)
    verify_encoder_binding()
    with np.load(checked(CACHE/'layout.npz',manifest['files']['layout.npz']),allow_pickle=False) as raw:
        lengths=np.array(raw['lengths']);baseline=np.array(raw['baseline'])
    starts=np.r_[0,np.cumsum(lengths)]
    require(len(lengths)==len(groups) and starts[-1]==len(baseline),'Candidate layout mismatch')
    for group,n in zip(groups,lengths):
        require(len(group['candidates'])==n==len(set(group['candidates'])),'Candidate universe mismatch')
    data=Layout(groups,lengths,starts,baseline)
    base=sparse.load_npz(checked(CACHE/'base8.npz',manifest['files']['base8.npz'])).tocsr()
    require(base.shape==(len(baseline),8) and np.isfinite(base.data).all(),'Invalid base8 data')
    energy=read(checked(ENERGY/'full-census.json',frozen['inputs']['old_inputs']['census_sha256']))
    joint=read(checked(OLD/'local-work/full-v4/census.json',frozen['inputs']['joint_census_sha256']))
    require(len(energy['records'])==len(joint['records'])==1280,'Census count differs')
    rich=[];scalars={m:[] for m in ('greedy','voracity','milp','separable','unlinked')}
    available=[];joint_available=[]
    for i,(group,e,j) in enumerate(zip(groups,energy['records'],joint['records'])):
        require(e['index']==j['index']==i and e['key']==j['key']==group['key'],'Query identity/order mismatch')
        require(e['candidates']==j['candidates']==lengths[i],'Candidate count mismatch')
        require(j['candidate_indices']==list(range(int(lengths[i]))),'Candidate order changed')
        old_available=e['common_spectra']>0
        require(j['common_spectra']==e['common_spectra'],'Measurement scope mismatch')
        with np.load(checked(ENERGY/'cache/full/queries'/f'{i:04d}.npz',e['features_sha256']),allow_pickle=False) as v:
            r=np.array(v['milp'])
        require(r.shape==(lengths[i],38) and np.isfinite(r).all(),'Invalid rich matrix')
        rich.append(r);available.append(old_available)
        path=(OLD/'local-work/full-v4'/j['file']).resolve()
        require(path.is_relative_to((OLD/'local-work/full-v4').resolve()),'Candidate path escaped bank')
        with np.load(checked(path,j['features_sha256']),allow_pickle=False) as v:
            require(set(v.files)==set(scalars)|{'certified','attempted'},'Joint schema mismatch')
            check_certificate_axes(v['attempted'],v['certified'],lengths[i])
            mask=make_mask(old_available,j['pair_count'],v['attempted'],v['certified'])
            require(mask==j['joint_available'],'Shared availability claim differs')
            for method in scalars:
                a=np.array(v[method]);require(a.shape==(lengths[i],) and np.isfinite(a).all(),'Invalid scalar')
                scalars[method].append(a)
        joint_available.append(mask)
    rich=np.concatenate(rich)
    scalar={m:np.concatenate(v) for m,v in scalars.items()}
    mask=np.repeat(np.array(joint_available,bool),lengths)
    matrices={'common_rich':rich}
    for method,a in scalar.items():
        name=method+'_joint' if method in ('greedy','voracity','milp') else method
        matrices[name]=project_joint(rich,a,mask)
    return data,base,matrices,np.array(available,bool),np.array(joint_available,bool),scalar


if __name__=='__main__':
    data,base,matrices,available,joint,scalar=load()
    result=dict(queries=len(data.groups),candidate_entries=len(data.baseline),base_shape=list(base.shape),
        matrices={k:list(v.shape) for k,v in matrices.items()},old_available=int(available.sum()),
        joint_available=int(joint.sum()),no_production_loader_imported=True,holdout_sealed=True,
        source_sha256=sha(__file__))
    (HERE/'rebuilt-inputs.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
