"""Independent dense-array replay of a preselected trace sample, plus full-bank invariants.

Uses bank.preflight only for frozen-input and identity guards. Never calls the
fingerprint implementation, opens fresh measurements, or uses answer comparisons.
"""
from __future__ import annotations
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'fragment_f3_20261207'
METHODS = ('greedy', 'voracity', 'milp', 'no_edges')
ALL_ARRAYS = METHODS + tuple(m+'_identity_removed' for m in METHODS[:3])
UNKNOWN = {'', 'unknown', '<unknown>', 'none', 'null', 'nan', 'na', 'n/a', '<na>', 'unspecified', 'not available'}


def require(value, message):
    if not value:
        raise AssertionError(message)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def write_new(path, value):
    path = Path(path)
    require(not path.exists(), 'receipt exists; preserve previous evidence')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def freeze_selection(bank):
    from bank import preflight
    corrected, groups, guards = preflight()
    old = read(OLD/'full-census.json')
    selected = [r for r in old['records'] if r['common_spectra'] >= 2 and r['edges'] > 0][:8]
    require(len(selected) == 8, 'fewer than eight qualifying old-census queries')
    cells = [dict(index=r['index'], candidate_indices=list(range(min(2,r['candidates']))),
                  pids=groups[r['index']]['pids'][:2], common_indices=r['common_indices'],
                  common_spectra=r['common_spectra'], trace_sha256=r['trace_sha256'],
                  new_features_path=f'queries/{r["index"]:04d}.npz') for r in selected]
    freeze = dict(rule='first eight old-census queries in frozen order with common_spectra>=2 and edges>0; first two candidates, every common spectrum; no replacements',
                  selected_queries=cells, selection_before_trace_reads=True,
                  labels_used=False, guards=guards, bank_freeze_sha256=sha(bank/'feature-freeze.json'),
                  audit_source_sha256=sha(__file__))
    path = HERE/'local-work/fingerprint-audit-selection.json'
    if path.exists():
        require(read(path) == freeze, 'predeclared audit selection/source changed')
    else:
        write_new(path, freeze)
    return freeze, corrected, groups, path


def independently_decode_energies(source, count):
    offsets = source['raw_energy_offsets']
    values = source['raw_energy_values']
    require(len(offsets) == count+1 and offsets[0] == 0 and offsets[-1] == len(values), 'energy layout')
    energies = np.full(count, np.nan)
    for i in range(count):
        row = values[offsets[i]:offsets[i+1]]
        if len(row) and np.isfinite(row).all() and np.all(row >= 0) and np.all(row == row[0]):
            energies[i] = row[0]
    return energies


def independent_vector(items, method, strata, energies, identity_removed=False):
    """Dense union-token and union-edge coordinates, independently aggregated."""
    ns = len(items)
    token_sets, graph_edges, selected_rows = [], [], []
    for si, item in enumerate(items):
        raw_nodes = item['graph']['nodes']
        lookup = {n['id']: n for n in raw_nodes}
        tokens = {}
        for key, node in lookup.items():
            parts = list(map(int, key.split(':')))
            require(len(parts) == 3 and parts[0] == node['peak'] and 0 <= parts[2] <= 4, 'stable token parser mismatch')
            token = (parts[1],parts[2])
            tokens[key] = (si,token) if identity_removed else token
        selected = list(item['results'][method]['assignment'])
        require(len(selected) == len(set(selected)) and set(selected).issubset(lookup), 'bad assignment IDs')
        require(len({lookup[key]['peak'] for key in selected}) == len(selected), 'peak exclusivity')
        edges = set() if method == 'no_edges' else {(tokens[p],tokens[n['id']]) for n in raw_nodes for p in n['parents']}
        token_sets.append(tokens)
        graph_edges.append(edges)
        selected_rows.append((lookup,selected))
    vocabulary = sorted({token for view in token_sets for token in view.values()},key=repr)
    token_index = {token:i for i,token in enumerate(vocabulary)}
    edge_vocabulary = sorted(set().union(*graph_edges),key=repr)
    edge_index = {edge:i for i,edge in enumerate(edge_vocabulary)}
    atoms = np.zeros((ns,len(vocabulary)))
    roots = np.zeros_like(atoms)
    links = np.zeros((ns,len(edge_vocabulary)))
    for si,item in enumerate(items):
        lookup,selected = selected_rows[si]
        tokens = token_sets[si]
        weights = item['graph']['weights']
        for key in selected:
            node = lookup[key]; child = tokens[key]; weight = weights[node['peak']]
            atoms[si,token_index[child]] += weight
            if node['root']: roots[si,token_index[child]] += weight
            parents = set() if method == 'no_edges' else {tokens[p] for p in node['parents'] if p in selected}
            for parent in parents: links[si,edge_index[parent,child]] += weight/len(parents)
    complete = np.array([len(key)==4 and all(v is not None and str(v).strip().casefold() not in UNKNOWN
                         and not (isinstance(v,(float,np.floating)) and not np.isfinite(v)) for v in key) for key in strata])
    pairs = [(i,j) for i in range(ns) for j in range(i+1,ns) if complete[i] and complete[j] and strata[i]==strata[j]]
    ordered = [(i,j) if energies[i]<energies[j] else (j,i) for i,j in pairs
               if np.isfinite(energies[i]) and np.isfinite(energies[j]) and energies[i]!=energies[j]]
    output = np.zeros(14)
    if pairs:
        values = np.array([[np.minimum(matrix[i],matrix[j]).sum() for matrix in (atoms,roots,links)] for i,j in pairs])
        output[:3],output[3:6] = values.mean(axis=0),values.std(axis=0,ddof=0)
    if ordered:
        values=[]
        for low,high in ordered:
            adjacency = np.zeros((len(vocabulary),len(vocabulary)))
            for parent,child in graph_edges[low] | graph_edges[high]:
                adjacency[token_index[parent],token_index[child]]=1.
            forward = np.minimum(atoms[high],atoms[low]@adjacency).sum()
            backward = np.minimum(atoms[low],atoms[high]@adjacency).sum()
            values.append((np.minimum(atoms[low],atoms[high]).sum(),
                           np.minimum(links[low],links[high]).sum(),forward,backward))
        output[6:10]=np.mean(values,axis=0)
    possible=ns*(ns-1)/2
    output[10:]=(len(pairs)/possible if possible else 0.,len(ordered)/possible if possible else 0.,bool(pairs),bool(ordered))
    return output


def audit(bank,freeze,corrected,selection_path):
    census=read(bank/'census.json')
    require(census['feature_freeze_sha256']==sha(bank/'feature-freeze.json')==freeze['bank_freeze_sha256'],'completed bank freeze differs')
    require(len(census['records'])==1280,'incomplete bank')
    arrays_checked=candidates_checked=0
    for record in census['records']:
        path=bank/record['file']
        require(sha(path)==record['features_sha256'],'new feature bytes changed')
        with np.load(path,allow_pickle=False) as arrays:
            require(set(arrays.files)==set(ALL_ARRAYS),'array key mismatch')
            shared=None
            for name in ALL_ARRAYS:
                value=arrays[name]
                require(value.shape==(record['candidates'],14),'new feature shape')
                require(np.isfinite(value).all() and np.all(value>=-1e-12) and np.all(value<=1+1e-12),'new feature range')
                if len(value):
                    if shared is None: shared=value[0,-4:].copy()
                    require(np.all(value[:,-4:]==shared),'query/method availability differs')
                if name.endswith('_identity_removed'):
                    require(np.array_equal(value[:,:10],np.zeros((len(value),10))),'cross-spectrum deletion retained identity features')
                if name=='no_edges':
                    require(np.array_equal(value[:,[2,5,7,8,9]],np.zeros((len(value),5))),'no-edge ablation retained relational coordinates')
                arrays_checked+=1
        candidates_checked+=record['candidates']
    details=[]; maximum_error=0.; graphs_replayed=0
    for selected in freeze['selected_queries']:
        qi=selected['index']; old=corrected['records'][qi]
        trace=OLD/'cache/full/queries'/f'{qi:04d}.jsonl.gz'
        energy=OLD/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
        require(sha(trace)==selected['trace_sha256'] and sha(energy)==old['features_sha256'],'old audit input changed')
        with np.load(energy,allow_pickle=False) as source:
            strata=source['strata'].tolist()
            energies=independently_decode_energies(source,selected['common_spectra'])
            row_ids=source['row_ids'].tolist()
        sample={ci:[] for ci in selected['candidate_indices']}
        with gzip.open(trace,'rt',encoding='utf-8') as stream:
            header=json.loads(next(stream))
            require(header['row_ids']==row_ids and header['source_indices']==selected['common_indices'],'sample spectrum alignment')
            # First two candidates are contiguous; read no later graph cells.
            for ci in selected['candidate_indices']:
                for source_index in selected['common_indices']:
                    item=json.loads(next(stream))
                    require(item['candidate_index']==ci and item['source_index']==source_index and item['pid']==selected['pids'][ci],'sample graph alignment')
                    payload=json.dumps(item['graph'],sort_keys=True,separators=(',',':')).encode()
                    require(hashlib.sha256(payload).hexdigest()==item['graph_sha256'],'sample graph hash')
                    sample[ci].append(item); graphs_replayed+=1
        with np.load(bank/selected['new_features_path'],allow_pickle=False) as result:
            for ci,items in sample.items():
                for method in ALL_ARRAYS:
                    removed=method.endswith('_identity_removed')
                    solver=method.removesuffix('_identity_removed')
                    expected=independent_vector(items,solver,strata,energies,identity_removed=removed)
                    actual=result[method][ci]
                    error=float(np.max(np.abs(expected-actual)))
                    require(np.allclose(expected,actual,rtol=1e-12,atol=1e-12),'independent fingerprint disagreement')
                    maximum_error=max(maximum_error,error)
                    details.append(dict(index=qi,candidate_index=ci,method=method,max_absolute_error=error))
    return dict(pass_all=True,independent_formula='dense global token/edge matrices and adjacency products; no fingerprint.py calls',
        audit_source_sha256=sha(__file__),selection_sha256=sha(selection_path),bank_census_sha256=sha(bank/'census.json'),
        queries_scanned=1280,arrays_scanned=arrays_checked,candidate_query_entries=candidates_checked,
        selected_queries=len(freeze['selected_queries']),selected_candidate_queries=sum(len(x['candidate_indices']) for x in freeze['selected_queries']),
        graphs_replayed=graphs_replayed,vectors_independently_reproduced=len(details),maximum_absolute_error=maximum_error,
        checks=details,identity_removed_first_ten_exactly_zero=True,no_edges_relational_coordinates_exactly_zero=True,
        query_method_availability_identical=True,no_labels_consulted=True,fresh_holdout_sealed=True,no_source_bank_modified=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bank',type=Path,default=HERE/'local-work/bank-v1')
    parser.add_argument('--freeze-only',action='store_true')
    parser.add_argument('--output',type=Path,default=HERE/'fingerprint-audit.json')
    args=parser.parse_args()
    bank=args.bank.resolve()
    freeze,corrected,groups,path=freeze_selection(bank)
    print(json.dumps(dict(selection_frozen=True,queries=[r['index'] for r in freeze['selected_queries']],selection_sha256=sha(path))),flush=True)
    if args.freeze_only:return
    require((bank/'census.json').exists(),'bank incomplete; selection preserved, no sample traces read')
    result=audit(bank,freeze,corrected,path)
    write_new(args.output,result)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2),flush=True)


if __name__=='__main__':
    main()
