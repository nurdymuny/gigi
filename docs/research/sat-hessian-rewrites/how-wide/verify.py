"""Verify the package and optionally replay the finite checks in a separate directory."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import csv, json, shutil, subprocess, sys, tempfile

base=Path(__file__).resolve().parent
def hashof(p):
    return sha256(p.read_bytes()).hexdigest()
def rows(file):
    with (base/'data'/(file+'.csv')).open() as f:
        return list(csv.DictReader(f))
assert __debug__
def main():
    files={}
    for line in (base/'SHA256SUMS').read_text().splitlines():
        h,name=line.split('  ',1)
        assert len(h)==64 and name not in files and hashof(base/name)==h, name
        files[name]=h
    print('File hashes:',len(files))
    r=json.loads((base/'data/receipt.json').read_bytes())
    assert all(files['data/'+f]==v for f,v in r['outputs'].items())
    assert files['check.py']==r['check'] and files['inputs.zip']==r['inputs']
    assert files['protocol.md']==r['protocol']
    from capacity import validate,cube
    report=json.loads((base/'data/supplement/chains.json').read_bytes())
    assert report['plan']==files['follow-up.md'] and report['source']==files['capacity.py']
    for record in rows('supplement/chains'):
        s=int(record['s'])
        G,A,B,entry=cube(s)
        cert=report['chains'][str(s)]
        assert validate(G,A,B,cert['full'])==int(record['capacity'])==2**(s-1)
        G.remove_edges_from(entry[1:])
        assert validate(G,A,B,cert['thin'])==int(record['thin'])==1
    print('Verified 14 flow certificates against their unsplit graphs')
    S=rows('sizes')
    assert Counter(r['sources'] for r in S)=={'0':831,'1':78}
    assert Counter(r['dim'] for r in S)=={'0':256,'1':592,'2':57,'3':4}
    assert min(int(r['cap']) for r in S)==136
    assert len({(r['seed'],r['h'],r['anchor']) for r in S})==168
    assert sum(int(r['corners']) for r in rows('shells') if r['t']!='0')==791
    assert sum(int(r['parallel']) for r in rows('switches'))==87380
    assert sum(int(r['subsets']) for r in rows('cube'))==65812
    assert sum(int(r['graphs']) for r in rows('dag'))==33867
    assert sum(int(r['sizes']) for r in rows('dag'))==202013
    assert sum(int(r['steps'] or 0) for r in rows('faces'))==11842
    assert sum(r['lhs']!=r['omitted_factor'] for r in rows('identity'))==10
    for n,num,small in [('1000',341,11),('2000',486,25)]:
        obs=[r for r in rows('transport') if r['n']==n]
        assert len(obs)==num and min(int(r['min_width']) for r in obs)==small
        assert all(int(r['passed']) for r in obs)
    tex=(base/'paper.tex').read_text(encoding='utf8')
    for r in rows('auxv'):
        if r['status']=='completed':
            assert (r['n']+' / '+r['seed']+' & '+' & '.join(r[k] for k in ('distance','W','cycles','refined','scope'))) in tex
    print('Verified reported aggregates and all ten comparison rows')
    if '--replay' in sys.argv:
        with tempfile.TemporaryDirectory(prefix='face-edition-') as folder:
            dst=Path(folder)
            for name in files:
                if name.endswith(('.py','.md')) or name=='inputs.zip':
                    shutil.copyfile(base/name,dst/name)
            for src in ['check.py','capacity.py','routes.py','plots.py']:
                subprocess.run([sys.executable,'-B',src],check=True,cwd=dst)
            for prefix in ('data/','figures/'):
                artifacts={p.relative_to(dst).as_posix():hashof(p) for p in (dst/prefix).rglob('*') if p.is_file()}
                expected={k:v for k,v in files.items() if k.startswith(prefix)}
                changed=[k for k in sorted(set(expected)|set(artifacts)) if expected.get(k)!=artifacts.get(k)]
                print(prefix,len(artifacts),'files; byte differences:',changed)
                assert not changed
    print('PASS')
if __name__=='__main__':
    main()
