"""Lossless evidence layers and sparse tensor views; no new decision model.

The authoritative node/peak/edge/result tables retain the full supplied graph
evidence. Token-level tensors are derived views and cannot replace those tables:
several explanation nodes can share a token while referring to different peaks.
"""
from collections import defaultdict
from copy import deepcopy
from dataclasses import asdict, replace
import hashlib
import json
import math
from numbers import Integral

METHODS=('greedy','voracity','milp','no_edges')
SCHEMA='candidate_evidence_layers_v1'
UNKNOWN={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}


def _canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)


def _clone(value):
    return json.loads(_canonical(value))


def _seal(obj):
    payload={k:v for k,v in obj.items() if k!='integrity_sha256'}
    return hashlib.sha256(_canonical(payload).encode()).hexdigest()


def _validate(obj):
    if obj.get('schema')!=SCHEMA or obj.get('integrity_sha256')!=_seal(obj):
        raise ValueError('layered evidence integrity mismatch')


def _graph(raw):
    from casmi.fragment_score import Graph,Node
    if set(raw)!={'weights','nodes','provenance'} or any(set(n)!={'id','peak','rho','root','parents'} for n in raw['nodes']):
        raise ValueError('unrecognized graph fields; cannot claim lossless storage')
    return Graph(tuple(raw['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in raw['nodes']),raw.get('provenance',''))


def _token(node):
    parts=list(map(int,node['id'].split(':')))
    if len(parts)!=3 or parts[0]!=node['peak'] or min(parts[:2])<0 or not 0<=parts[2]<=4:
        raise ValueError('node token coordinates disagree with peak provenance')
    return parts[1],parts[2]


def _energy_value(value):
    number=float(value)
    if math.isfinite(number):return number
    return {'nonfinite':'nan' if math.isnan(number) else 'positive_infinity' if number>0 else 'negative_infinity'}


def build_layered(candidate_id, observations, provenance):
    """Preserve one candidate's measured graph evidence for all four methods.

    Each input observation has spectrum_id, source_index, stratum, raw_energy,
    prepared_mz/intensity, graph and results. None graph/results means graph
    evidence unavailable, never a successful empty assignment; supplied peaks
    can still be present. No-edge results retain
    their explicit separate graph variant. Input mappings are never modified.
    """
    from casmi.fragment_score import Problem
    if isinstance(candidate_id,bool) or not isinstance(candidate_id,(str,Integral)):
        raise ValueError('candidate ID must be an opaque string or integer')
    if isinstance(candidate_id,Integral):candidate_id=int(candidate_id)
    observations=list(observations)
    identifiers=[row['spectrum_id'] for row in observations]
    if any(isinstance(x,bool) or not isinstance(x,(str,Integral)) for x in identifiers):
        raise ValueError('spectrum IDs must be opaque strings or integers')
    if len(identifiers)!=len(set(identifiers)):
        raise ValueError('spectrum identifiers must be unique')
    if not provenance:
        raise ValueError('source provenance is required')
    stored=[]
    for row in observations:
        if isinstance(row['source_index'],bool) or not isinstance(row['source_index'],Integral) or row['source_index']<0:
            raise ValueError('source index must be a nonnegative integer')
        if set(row)!={'spectrum_id','source_index','stratum','raw_energy','prepared_mz','prepared_intensity','graph','results'}:
            raise ValueError('unrecognized observation fields; cannot silently discard measurements')
        if len(row['stratum'])!=4:
            raise ValueError('stratum requires adduct, polarity, instrument and source')
        if any(v is not None and not isinstance(v,str) for v in row['stratum']):
            raise ValueError('condition metadata must be measured strings or explicit None')
        energy=None if row['raw_energy'] is None else [_energy_value(v) for v in row['raw_energy']]
        mz=row['prepared_mz']; intensity=row['prepared_intensity']
        if ((mz is None)!=(intensity is None) or (mz is not None and
            (len(mz)!=len(intensity) or any(not math.isfinite(float(x)) or x<=0 for x in mz)
             or any(not math.isfinite(float(x)) or x<0 for x in intensity)))):
            raise ValueError('prepared peak arrays must have paired finite physical axes')
        value=dict(spectrum_id=int(row['spectrum_id']) if isinstance(row['spectrum_id'],Integral) else row['spectrum_id'],source_index=int(row['source_index']),
                   stratum=_clone(row['stratum']),raw_energy=energy,
                   prepared_mz=_clone(row['prepared_mz']),prepared_intensity=_clone(row['prepared_intensity']))
        if row['graph'] is None:
            if row['results'] is not None:
                raise ValueError('unknown graph cannot have measured solver results')
            value.update(graph_available=False,graph_variants=None,assignments=None)
            stored.append(value)
            continue
        if set(row['results'])!=set(METHODS):
            raise ValueError('measured observation requires all four stored methods')
        graph=_graph(row['graph'])
        if (mz is None or intensity is None or len(mz)!=len(graph.weights) or len(intensity)!=len(mz)
            or any(not math.isfinite(float(x)) or x<=0 for x in mz)
            or any(not math.isfinite(float(x)) or x<0 for x in intensity)):
            raise ValueError('prepared peak axes must match measured graph weights')
        for node in row['graph']['nodes']:_token(node)
        bare=replace(graph,nodes=tuple(replace(node,parents=()) for node in graph.nodes))
        variants={'original':dict(graph=_clone(asdict(graph)),sha256=graph.digest),
                  'no_edges':dict(graph=_clone(asdict(bare)),sha256=bare.digest)}
        assignments={}
        for method in METHODS:
            used=bare if method=='no_edges' else graph
            result=_clone(row['results'][method])
            if any(name in result and result[name]!=.5 for name in ('kappa','lambda_m')):
                raise ValueError('stored objective parameters differ from frozen graph objective')
            if 'graph_sha256' in result and result['graph_sha256']!=used.digest:
                raise ValueError('solver graph provenance differs')
            score=Problem(used,.5,.5).score(result['assignment'])
            if not math.isfinite(result['score']) or abs(score-result['score'])>1e-10:
                raise ValueError('stored solver assignment score differs')
            assignments[method]=dict(variant='no_edges' if method=='no_edges' else 'original',result=result)
        value.update(graph_available=True,graph_variants=variants,assignments=assignments)
        stored.append(value)
    obj=dict(schema=SCHEMA,candidate_id=candidate_id,provenance=_clone(provenance),
             observations=stored,semantics='authoritative evidence plus tensor views; no trained geometry or new ranking decision',
             methods=list(METHODS),hydrogen_shift_encoding='stored 0..4 equals physical shift -2..2 plus two')
    obj['integrity_sha256']=_seal(obj)
    return obj


def _coo(mapping,shape):
    keys=sorted(mapping)
    return dict(shape=list(shape),indices=[list(k) for k in keys],values=[mapping[k] for k in keys],
                storage='COO',zero_semantics='zero only within an available graph slice; consult graph_available_mask for unavailable slices')


def tensor_view(obj,method):
    """Return sparse spectrum×token and spectrum×parent×child views.

    Node provenance is retained alongside aggregate tensors. This function does
    not reduce spectra to a 14-vector or fit/use a learned metric.
    """
    _validate(obj)
    if method not in METHODS:raise ValueError('unknown stored method')
    observations=obj['observations']
    tokens=sorted({_token(n) for row in observations if row['graph_available']
                   for n in row['graph_variants']['original']['graph']['nodes']})
    token_index={token:i for i,token in enumerate(tokens)}
    selected_mass=defaultdict(float);root_mass=defaultdict(float);selected_parent=defaultdict(float)
    allowed_parent={};node_provenance=[]
    for si,row in enumerate(observations):
        if not row['graph_available']:continue
        selected_record=row['assignments'][method]
        raw=row['graph_variants'][selected_record['variant']]['graph']
        nodes={node['id']:node for node in raw['nodes']}
        selected=set(selected_record['result']['assignment'])
        for node in raw['nodes']:
            child=token_index[_token(node)]
            node_provenance.append(dict(spectrum_index=si,node_id=node['id'],peak_index=node['peak'],
                token_index=child,rho=node['rho'],root=node['root'],selected=node['id'] in selected,
                parent_node_ids=list(node['parents'])))
            for parent in node['parents']:
                allowed_parent[si,token_index[_token(nodes[parent])],child]=True
            if node['id'] not in selected:continue
            weight=raw['weights'][node['peak']]
            selected_mass[si,child]+=weight
            if node['root']:root_mass[si,child]+=weight
            parents={token_index[_token(nodes[parent])] for parent in node['parents'] if parent in selected}
            for parent in parents:selected_parent[si,parent,child]+=weight/len(parents)
    size=(len(observations),len(tokens))
    return dict(candidate_id=obj['candidate_id'],method=method,spectrum_ids=[r['spectrum_id'] for r in observations],
                tokens=[list(token) for token in tokens],graph_available_mask=[r['graph_available'] for r in observations],
                measurement_available_mask=[r['prepared_mz'] is not None and r['prepared_intensity'] is not None for r in observations],
                measurement_mask_semantics='paired prepared arrays supplied and validated; does not guarantee informative signal',
                selected_mass=_coo(selected_mass,size),root_mass=_coo(root_mass,size),
                selected_parent_mass=_coo(selected_parent,(size[0],size[1],size[1])),
                allowed_parent=_coo(allowed_parent,(size[0],size[1],size[1])),
                node_provenance=node_provenance,source_integrity_sha256=obj['integrity_sha256'])


def comparability(obj):
    """Separate metadata applicability, measured availability and energy order."""
    _validate(obj)
    rows=obj['observations'];complete=[];energies=[]
    for row in rows:
        complete.append(all(v is not None and str(v).strip().casefold() not in UNKNOWN for v in row['stratum']))
        raw=row['raw_energy']
        valid=bool(raw) and all(isinstance(v,(float,int)) and math.isfinite(v) and v>=0 for v in raw)
        energies.append(raw[0] if valid and all(v==raw[0] for v in raw) else None)
    metadata_pairs=[];graph_pairs=[];energy_pairs=[]
    for i in range(len(rows)):
        for j in range(i+1,len(rows)):
            if not complete[i] or not complete[j] or rows[i]['stratum']!=rows[j]['stratum']:continue
            metadata_pairs.append([i,j])
            if not rows[i]['graph_available'] or not rows[j]['graph_available']:continue
            graph_pairs.append([i,j])
            if energies[i] is not None and energies[j] is not None and energies[i]!=energies[j]:
                energy_pairs.append([i,j] if energies[i]<energies[j] else [j,i])
    return dict(spectrum_ids=[r['spectrum_id'] for r in rows],metadata_pairs=metadata_pairs,
                graph_pairs=graph_pairs,energy_pairs=energy_pairs,
                energy_pair_orientation='lower measured energy to higher measured energy; not elapsed time')


def dumps(obj):
    _validate(obj)
    return json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n'


def loads(text):
    obj=json.loads(text)
    _validate(obj)
    return obj


def reconstruct_observations(obj):
    """Recover supplied measurement/graph/result records, JSON-normalized.

    Nonfinite energy values are explicitly tagged in storage and restored as
    their numeric kinds. Tuple/list storage distinctions and NaN payload bits
    are not part of this semantic roundtrip contract.
    """
    _validate(obj)
    output=[]
    for row in obj['observations']:
        restored={key:deepcopy(row[key]) for key in ('spectrum_id','source_index','stratum','raw_energy','prepared_mz','prepared_intensity')}
        if restored['raw_energy'] is not None:
            restored['raw_energy']=[{'nan':float('nan'),'positive_infinity':float('inf'),'negative_infinity':float('-inf')}[v['nonfinite']]
                                    if isinstance(v,dict) else v for v in restored['raw_energy']]
        restored['graph']=deepcopy(row['graph_variants']['original']['graph']) if row['graph_available'] else None
        restored['results']={method:deepcopy(row['assignments'][method]['result']) for method in METHODS} if row['graph_available'] else None
        output.append(restored)
    return output
