"""Independent raw-graph ledger for the preserved pre-ranking incident."""
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
DEST=HERE/'local-work/certification-incident'
UNKNOWN={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def audit():
    case=json.loads((DEST/'case.json').read_text())
    saved=json.loads((DEST/'v1-reproduction.json').read_text())
    observations=case['observations']
    # Rebuild only the global index table; no JointProblem.score or search calls.
    index=[(si,node['id']) for si,row in enumerate(observations) for node in row['graph']['nodes']]
    p=[];q=[]
    for i,row in enumerate(observations):
        for j,other in enumerate(observations[i+1:],i+1):
            a=row['stratum'];b=other['stratum']
            known=lambda s:len(s)==4 and all(v is not None and str(v).strip().casefold() not in UNKNOWN for v in s)
            if not known(a) or not known(b) or a!=b:continue
            p.append((i,j))
            def energy(raw):
                if not raw or not all(math.isfinite(x) and x>=0 for x in raw) or len(set(raw))!=1:return None
                return raw[0]
            ei=energy(row['raw_energy']);ej=energy(other['raw_energy'])
            if ei is not None and ej is not None and ei!=ej:q.append((i,j) if ei<ej else (j,i))
    details={}
    for method in ('greedy','voracity','milp'):
        selected=saved[method]['assignment']
        assert len(selected)==len(set(selected)) and all(0<=i<len(index) for i in selected)
        by_spectrum=[set() for _ in observations]
        for i in selected:
            si,node=index[i];by_spectrum[si].add(node)
        bases=[];masses=[];links=[];selected_peaks=[]
        for row,chosen in zip(observations,by_spectrum):
            graph=row['graph'];nodes={n['id']:n for n in graph['nodes']}
            peaks=[nodes[key]['peak'] for key in chosen]
            assert len(peaks)==len(set(peaks))
            selected_peaks.append(len(peaks))
            token=lambda key:tuple(map(int,key.split(':')[1:]))
            mass={}
            base=[]
            for key in sorted(chosen):
                node=nodes[key];w=graph['weights'][node['peak']]
                supported=node['root'] or bool(chosen.intersection(node['parents']))
                base.append(w*(1-.5*node['rho']**2-(0 if supported else .5)))
                t=token(key);mass[t]=mass.get(t,0.)+w
            bases.append(math.fsum(base));masses.append(mass)
            links.append({(token(parent),token(node['id'])) for node in graph['nodes'] for parent in node['parents']})
        identity=math.fsum(math.fsum(min(masses[i].get(t,0.),masses[j].get(t,0.)) for t in masses[i].keys()|masses[j].keys()) for i,j in p)/len(p) if p else 0.
        energy_values=[]
        for low,high in q:
            parents={}
            for parent,child in links[low]|links[high]:parents.setdefault(child,set()).add(parent)
            energy_values.append(math.fsum(min(masses[high].get(c,0.),math.fsum(masses[low].get(parent,0.) for parent in ps)) for c,ps in parents.items()))
        energy=math.fsum(energy_values)/len(q) if q else 0.
        base=math.fsum(bases)/len(observations)
        score=base+.25*identity+.25*energy
        assert abs(score-saved[method]['score'])<1e-12
        details[method]=dict(feasible=True,selected_peaks_per_spectrum=selected_peaks,base=base,identity=identity,energy=energy,
                             independently_recomputed_score=score,saved_score=saved[method]['score'],absolute_error=abs(score-saved[method]['score']))
    violation=details['greedy']['independently_recomputed_score']-saved['milp']['bound']
    assert violation>1e-8
    result=dict(pass_all=True,scope='raw-graph independent feasibility/score audit; no optimization and no labels',
                source_sha256=sha(Path(__file__)),case_sha256=sha(DEST/'case.json'),reproduction_sha256=sha(DEST/'v1-reproduction.json'),
                methods=details,compatible_pairs=len(p),energy_pairs=len(q),
                feasible_greedy_exceeds_claimed_bound=violation,search_assignment_is_valid=True,
                conclusion='The preserved greedy/Voracity assignments are feasible and their scores are correct. The preserved MILP certificate is contradicted by a feasible assignment; this is not a search-score error.',
                no_frozen_source_changed=True,no_fresh_measurements_read=True)
    out=DEST/'independent-search-audit.json'
    if out.exists():raise ValueError('preserve previous diagnostic receipt')
    out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':audit()
