"""Independent proof-input, spectral, QPE and aggregate receipt replay."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
import json
import hashlib
import random
import math
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

HERE=Path(__file__).resolve().parent
DELTA=F(1,40);SHOTS=101


def read(n):return json.loads((HERE/n).read_text())
def close(a,b,tol=1e-8):assert abs(a-b)<=tol,(a,b,tol)


def verify_panel(cases):
    rng=random.Random(2026122219)
    for k,L in enumerate((2,3,4)):
        sites=[(r,j) for r in range(2) for j in range(L)];edges=[(i,j) for i,j in combinations(range(2*L),2)
                     if sum(abs(a-b) for a,b in zip(sites[i],sites[j]))==1]
        tpl=[(i,j,rng.choice((0,1)),rng.choice((0,1)),rng.choice((-1,1))) for i,j in edges]
        z=max(sum(i in e for e in edges) for i in range(2*L))
        for j in (0,1):
            c=cases[2*k+j];assert (c['L'],c['n'],c['z'],c['id'])==(L,4*L,z,f'L{L}-'+('weak' if j==0 else 'stress'))
            assert c['edges']==[list(e) for e in edges] and c['template']==[list(e) for e in tpl]
            eps=(F(4)-F(z,2))/(4*len(edges)) if j==0 else F(1,4);assert F(c['epsilon'])==eps
            a={(2*i,2*i+1):F(1) for i in range(2*L)}
            for i,jj in edges:
                for p,q in product(range(2),repeat=2):a[2*i+p,2*jj+q]=F(1,8)
            b={(2*i+p,2*jj+q):eps*s for i,jj,p,q,s in tpl};h={e:v+b.get(e,0) for e,v in a.items()}
            for name,expect in [('H0',a),('V',b),('H',h)]:assert {(i,j):F(w) for i,j,w in c[name]}=={e:v for e,v in expect.items() if v}


def independent_matrix(c,name):
    n=c['n'];st=[b for b in range(1<<n) if b.bit_count()==n//2];ix={b:i for i,b in enumerate(st)}
    # Scatter column-wise direct XX+YY+ZZ matrix elements, independent
    # from the runner's vectorized signed-swap representation.
    rr=[];cc=[];vv=[]
    for j,b in enumerate(st):
        diag=F(0)
        for a,z,w in c[name]:
            w=F(w)
            if (b>>a&1)==(b>>z&1):diag+=w
            else:diag-=w;rr.append(ix[b^((1<<a)|(1<<z))]);cc.append(j);vv.append(float(2*w))
        rr.append(j);cc.append(j);vv.append(float(diag))
    H=coo_matrix((vv,(rr,cc)),shape=(len(st),len(st))).tocsr()
    q=np.zeros(len(st));neel=np.zeros(len(st));d=n//2
    for j,b in enumerate(st):
        if all(((b>>(2*i))&3) in (1,2) for i in range(d)):
            q[j]=(-1)**sum((b>>(2*i+1))&1 for i in range(d))/np.sqrt(2**d)
        if b==sum(1<<(2*i) for i in range(d)):neel[j]=1
    return H,q,neel


def check_cert(c,cert,ctl):
    z=c['z'];E0=F(-3*c['dimers']);g=F(4)-4*F(1,8)*z;vs=[F(w) for _,_,w in c['V']]
    b=3*sum(map(abs,vs));r2=3*sum(v*v for v in vs);D=2*g-b
    for k,v in dict(E0=E0,g=g,b=b,r2=r2,D=D).items():assert F(cert[k])==v
    assert cert['global_ok']==(b<g) and cert['conditional']==(D>0)
    assert (F(cert['overlap_lower']) if D>0 else cert['overlap_lower'])==(max(F(0),1-r2/D**2) if D>0 else None)
    if D>0:assert F(cert['energy_lower'])==E0-r2/D
    else:assert cert['energy_lower'] is None
    if b<g:
        p=F(cert['overlap_lower'])*F(3,4);assert p==F(cert['per_shot_lower'])
        tail=sum(F(math.comb(101,j))*p**j*(1-p)**(101-j) for j in range(51))
        close(float(tail),cert['median_failure'],1e-14)
    else:assert cert['per_shot_lower'] is None and cert['median_failure'] is None
    w=[F(z) for i,j,z in c['H']];alpha=2*sum(map(abs,w))+abs(sum(w)+E0);assert alpha==F(cert['alpha'])
    assert F(cert['identity'])==-(sum(w)+E0) and cert['lcu_terms']==len(w)+(cert['identity']!='0')
    M=cert['M'];assert M>=6*F(355,113)*alpha/DELTA and M//2<6*F(355,113)*alpha/DELTA and M&(M-1)==0
    assert ctl['H0_exact'] and ctl['mutation_detected'] and F(ctl['seed_norm'])==2**c['dimers'] and F(ctl['mean'])==0 and F(ctl['residual_squared'])==r2
    A,q,_=independent_matrix(c,'H0');V,_,_=independent_matrix(c,'V')
    assert np.linalg.norm(A@q-float(E0)*q)<1e-12 and abs(q@(V@q))<1e-12
    close(float(np.linalg.norm(V@q)**2),float(r2),1e-10)


def dense_distribution(H,v,E0,alpha,M):
    en,Q=np.linalg.eigh(H.toarray());x=(en-E0)/alpha;assert max(abs(x))<=1+1e-10
    phi=np.arccos(np.clip(x,-1,1))/(2*np.pi);weight=(Q.T@v)**2;bins=np.arange(M)/M;out=np.zeros(M)
    for s in (-1,1):
        dif=(s*phi[:,None]-bins[None,:]+.5)%1-.5
        probs=(np.sinc(M*dif)/np.sinc(dif))**2
        out+=(weight@probs)/2
    return out


def check_quantum(c,cert,H,seed,name,record,ref,pre):
    for k,v in pre.items():assert record[k]==v
    if record['status']!='ok':return False
    file=HERE/record['file'];data=np.load(file);g=data['moments'];P=data['probability'];M=cert['M']
    assert len(g)==len(P)==M and record['M']==M and record['queries_per_shot']==M-1 and record['queries_registered']==101*(M-1)
    E0=float(F(cert['E0']));alpha=float(F(cert['alpha']));A=lambda v:(H@v-E0*v)/alpha
    a=seed;b=A(seed);close(float(a@a),g[0]);close(float(a@b),g[1])
    for i in range(2,16):a,b=b,2*A(b)-a;close(float(seed@b),g[i],1e-10)
    folded=np.zeros(M);folded[0]=M*g[0]
    for k in range(1,M):folded[k]+=(M-k)*g[k];folded[M-k]+=(M-k)*g[k]
    raw=np.fft.ifft(folded).real/M;assert raw.min()>-5e-9 and abs(raw.sum()-1)<1e-9
    expected=np.maximum(raw,0);expected/=expected.sum();assert np.max(abs(P-expected))<1e-11
    if c['n']==8:
        dense=dense_distribution(H,seed,E0,alpha,M)
        assert np.sum(abs(P-dense))<1e-6
    if name=='dimer' and cert['global_ok']:
        assert ref['overlap']['dimer']>=float(F(cert['overlap_lower']))-1e-8
    samples=np.random.default_rng(record['rng_seed']).choice(M,size=SHOTS,p=P)
    assert np.array_equal(samples,data['samples'])
    E=E0+alpha*np.cos(np.arange(M)*2*np.pi/M);est=float(np.median(E[samples]));close(est,record['estimate'])
    truth=ref['energy'];good=float(P[abs(E-truth)<=float(DELTA)].sum());close(good,record['in_tolerance_probability']);close(abs(est-truth),record['error'])
    assert record['accurate']==(abs(est-truth)<=float(DELTA));return True


def main():
    cases=read('panel.json');assert len(cases)==6;verify_panel(cases)
    certs=read('certificates.json');ctl=read('controls.json');assert ctl['passed'] and ctl['unseen_lower_state']
    general=read('results.json');checks=0;weak=[];dmrg=0
    for c,cert,cn in zip(cases,certs,ctl['checks']):
        check_cert(c,cert,cn);checks+=1
        if c['id'] not in general['results']:continue
        row=read(c['id']+'-result.json');pre=read(c['id']+'-pretruth.json');assert row['certificate']==cert and row['walk']==pre['walk']
        H,q,n=independent_matrix(c,'H');ref=row['reference'];w,v=eigsh(H,k=2,which='SA',v0=np.random.default_rng(333).normal(size=len(q)),tol=1e-12)
        ix=np.argsort(w);w=w[ix];v=v[:,ix];close(float(w[0]),ref['energy'],1e-7)
        if ref['unique_numerical']:
            close(float(abs(q@v[:,0])**2),ref['overlap']['dimer'],1e-7);close(float(abs(n@v[:,0])**2),ref['overlap']['neel'],1e-7)
        for arm,seed in (('dimer',q),('neel',n)):check_quantum(c,cert,H,seed,arm,row['quantum'][arm],ref,pre['quantum'][arm])
        if row['walk'] is not None:
            g=np.load(HERE/row['quantum']['dimer']['file'])['moments'];assert np.max(abs(g[:16]-row['walk']['moments']))<1e-10
        cl=row['classical']
        best=min(((arm,r['total_seconds']) for arm,r in cl.items() if r['status']=='ok' and r.get('accurate')),key=lambda p:p[1]);assert row['fastest_classical']==list(best)
        for arm,r in cl.items():
            if 'energy' in r:close(abs(r['energy']-ref['energy']),r['error']);assert r['accurate']==(r['error']<=float(DELTA))
            if arm=='dmrg' and r['status']=='ok':
                assert r['energy']>=ref['energy']-1e-7;dmrg+=1
                if c['n']==8:assert r['mpo_check']<1e-11
        t=row['quantum']['dimer']['seconds']+row['assembly_seconds']+cert['analytic_seconds'];close(t,row['hybrid_seconds'])
        assert row['runtime_win']==(row['quantum']['dimer']['status']=='ok' and row['quantum']['dimer']['accurate'] and t<best[1])
        if c['id'].endswith('weak'):weak.append(row)
        print(c['id'],'verified',flush=True)
    assert general['gates']['runtime']==(sum(r['runtime_win'] for r in weak)>=2)
    assert not general['gates']['competition']
    receipt=dict(passed=True,certificates=checks,cases=general['cases'],dmrg_successful=dmrg,
                 results_sha256=hashlib.sha256((HERE/'results.json').read_bytes()).hexdigest())
    with (HERE/'verification.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(receipt,f,indent=1);f.write('\n')
    print(receipt,flush=True)


if __name__=='__main__':main()
