"""Export exact archived observations plus independent Python reference answers.

Usage: python scripts/voracity_export.py PATH_TO_BIOCHAR_REPO
The source cohort is unchanged; development controls have a separate label.
"""
import hashlib,json,sys
from pathlib import Path
bio=Path(sys.argv[1]);sys.path.insert(0,str(bio))
from experiments.voracity_search.verify import load_cases
from experiments.voracity_dual.algorithm import solve
from experiments.voracity_dual.controls import coherent,pair
cases=[(c.name,c.problem,'archived') for c in load_cases()]
cases += [(f'coherent_{s}',coherent(s)[0],'development') for s in (0,1,4,7)]
cases += [('double_fillers',pair(double=True,fillers=15)[0],'development'),('two_pairs',pair(two=True,fillers=15)[0],'development')]
rows=[]
for name,p,kind in cases:
    expected={}
    for method in ('forward','forward_swap','backward','hybrid','v2'):
        a=solve(p,method)
        expected[method]={'support':list(a.fit.support),'loss':a.fit.loss,'backward_status':a.backward_status,'swap_status':a.swap_status,'selected_branch':a.selected_branch,'coefficients':a.fit.coefficients.tolist()}
    rows.append(dict(name=name,kind=kind,dictionary=p.dictionary.tolist(),observation=p.observation.tolist(),noise=p.noise_bound,budget=p.budget,expected=expected))
out=Path(__file__).resolve().parents[1]/'tests/fixtures/voracity'
out.mkdir(parents=True,exist_ok=True)
archive=bio/'experiments/voracity_search/evidence/inputs.npz'
data={'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'reference_sha256':hashlib.sha256((bio/'experiments/voracity_dual/algorithm.py').read_bytes()).hexdigest(),'cases':rows}
(out/'reference.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n',encoding='utf-8')
print('Exported',len(rows),'cases; original archive',data['archive_sha256'])
