"""Finite checks on the named records only. Python 3.12, mpmath. See protocol.md."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as Fr
from itertools import combinations, product
from math import comb, ceil, log2
from hashlib import sha256
from random import Random
from zipfile import ZipFile
import csv, json, re, sys
from mpmath import iv

root = Path(__file__).resolve().parent
out = root / 'data'
out.mkdir(exist_ok=True)
def digest(p):
    return sha256((root / p).read_bytes()).hexdigest()
assert __debug__
assert digest("protocol.md") == "7feca3393394b989db13b7d9e86e1f8c6008788f51d1d62fdeB21938f9514665".lower()
assert digest("inputs.zip") == "0ce2646e92599f44c5e474f509c292805c11168657fb4d13ec57eaee8c951180"
zipin = ZipFile(root / 'inputs.zip')
assert zipin.comment.decode() == "452f2a8b736cb2c53e83701af7ddd6aa63dd218c"
docs = 'docs/research/sat-hessian-rewrites/'
flat = json.loads(zipin.read(docs+'flat-faces/receipt.json'))
joint = {x['name']:x for x in json.loads(zipin.read(docs+'joint-support/evidence.json'))}
report = dict(pin=zipin.comment.decode(), protocol=digest('protocol.md'),
              inputs=digest('inputs.zip'), check=digest('check.py'))

def table(name, rows):
    with (out / (name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(name,len(rows),flush=True)

def extract():
    levels = [dict(fixture=f['name'],n=f['n'],**r) for f in flat['small'] for r in f['levels']]
    assert len(levels)==44 and sum(not r['same'] for r in levels)==26
    assert sum(not r['vertices'] for r in levels)==4
    table('registered',levels)
    for prefix,keys in [('faces', ['single','chosen','overlap','added','steps','peak','min_dim']),
                        ('auxv',['distance','W','scope','cycles','refined'])]:
        rows=[]
        for path in zipin.namelist():
            if not Path(path).name.startswith(prefix+'_'): continue
            n,k=map(int,Path(path).stem.split('_')[1:])
            txt=zipin.read(path).decode()
            row=dict(n=n,seed=k,file=Path(path).name,status='unsolved' if 'unsolved' in txt else 'completed')
            vals=['']*len(keys)
            if row['status']=='completed':
                if prefix=='faces':
                    vals=list(map(int,re.search(r'free-and-occurring (\d+).*?safe sets (\d+),.*?far set \d+ overlap (\d+).*?r_eff=(\d+).*?walk: (\d+) edges, peak V=(\d+).*?dimension min (\d+)',txt,re.S).groups()))
                    assert vals[5]>n//10000
                else:
                    vals=list(re.search(r' d=([\d.]+)n \|W\|=(\d+).*?WYYZ core ([\d.]+).*?support-cycle core ([\d.]+).*?refined core ([\d.]+)',txt).groups())
            rows.append({**row,**dict(zip(keys,vals,strict=True))})
        assert len(rows)==(12 if prefix=='faces' else 11)
        assert sum(r['status']=='unsolved' for r in rows)==1
        table(prefix,sorted(rows,key=lambda r:(r['n'],r['seed'])))

def bounds():
    iv.dps=42
    f=iv.mpf
    L=iv.ln
    p,c,u,eta,alpha,t=map(f,['.0176','.0625','.018','.0001','4.2','4.4'])
    p0=iv.exp(-3*t/8)
    D=u*L(u/p0)+(1-u)*L((1-u)/(1-p0))
    a=L(2)-t/8+eta*(1+L(t/(8*eta)))-D+alpha*L(alpha/t)+t-alpha
    b=-p*L(p)-(1-p)*L(1-p)+alpha*(21*p**2+511*p**3)-c*L(8)
    r=3*alpha
    vals=[('unsupported',a,'<','-.00024'),('pairs',b,'<','0'),
          ('unused',iv.exp(-r),'<','.000004'),
          ('tail32',iv.exp(-r+32*(1+L(r/32))),'<','.00004'),
          ('eligible',u-f('.00005')-f('.000004')-3*eta,'>','.0176'),
          ('priority',p*p/(p+2*c),'>','.002172')]
    for _,x,s,y in vals:
        assert (x<f(y) if s=='<' else x>f(y))
    table('bounds',[dict(term=k,interval=str(x),sense=s,bound=y) for k,x,s,y in vals])

def fixtures():
    A=['HHHH','OHHH','OOHH','OOOH','OOOO']
    B=[A[0],'HHHO',*A[2:]]
    edges=lambda seq: [(i,j) for i,j in combinations(range(5),2) if sum(x!=y for x,y in zip(seq[i],seq[j]))==1]
    assert edges(A)==[(0,1),(1,2),(2,3),(3,4)] and edges(B)==[(0,1),(2,3),(3,4)]
    assert not any(i<2<=j for i,j in edges(A) if (i,j)!=(1,2))
    cube=[]
    for d in range(1,5):
        n=2**d
        adj=[sum(1<<(i^(1<<j)) for j in range(d)) for i in range(n)]
        minimum=n
        for mask in range(2**n):
            u=mask.bit_count()
            bd=0
            for i in range(n):
                if mask>>i&1: bd|=adj[i]
            count=(bd&~mask).bit_count()
            assert d*count**2*n**2>=2*u**2*(n-u)**2
            if n<=4*u<=3*n: minimum=min(minimum,count)
        cube.append(dict(d=d,subsets=2**n,balanced_boundary_min=minimum))
    table('cube',cube)
    dags=[]
    for d in range(1,7):
        E=list(combinations(range(d),2))
        for code in range(1<<len(E)):
            adj=[0]*d
            for k,(i,j) in enumerate(E):
                if code>>k&1: adj[i]|=1<<j
            degree=max(a.bit_count() for a in adj)
            best=[d+1]*(d+1)
            for mask in range(1,2**d):
                children=0
                for i in range(d):
                    if mask>>i&1: children|=adj[i]
                if not children&~mask:
                    size=mask.bit_count()
                    best[size]=min(best[size],(mask&~children).bit_count())
            assert all(best[m]<=max(best[d],degree)*m.bit_length() for m in range(1,d+1))
        dags.append(dict(n=d,graphs=1<<len(E),sizes=d*(1<<len(E))))
    table('dag',dags)

# Signed literals are 1-based, bit 0 is variable 1.
def literals(F):
    return [(sum(1<<(abs(l)-1) for l in C),sum(1<<(-l-1) for l in C if l<0)) for C in F]

def profile(F,x):
    return [(x^neg)&mask for mask,neg in F]

def indices(m):
    while m:
        b=m&-m
        yield b.bit_length()-1
        m^=b

def geometry(n,F):
    adj=[0]*n
    deg=[0]*n
    for mask,_ in F:
        for v in indices(mask):
            adj[v] |= mask^(1<<v)
            deg[v]+=1
    return adj,deg

def eligible(F,x,deg):
    ok=sum(1<<i for i,d in enumerate(deg) if 1<=d<=31)
    for (scope,neg) in F:
        hit=scope&(x^neg)
        if not hit: ok&=~scope
        elif not hit&(hit-1): ok&=~hit
    return ok

def larger(n,k):
    # Input portion only of flat-faces/replay.py; never call the recorded search.
    mask=(1<<64)-1
    state=0x9E3779B97F4A7C15^(k*0x2545F4914F6CDD1D&mask)
    def rnd():
        nonlocal state
        state^=state<<13&mask
        state^=state>>7
        state^=state<<17&mask
        return state
    for _ in range(20): rnd()
    F=[]
    for _ in range(21*n//5):
        vs=[]
        while len(vs)<3:
            v=rnd()%n
            if v not in vs: vs.append(v)
        F.append([(-1 if rnd()%2 else 1)*(v+1) for v in vs])
    return literals(F)

def transport():
    results=[]
    endpoints=[]
    for rec in flat['large']:
        n,k=rec['n'],rec['seed']
        F=larger(n,k)
        adj,deg=geometry(n,F)
        q,s=176*n//10000,217*n//100000
        def priority(tag,values):
            rng=Random(':'.join(map(str,[tag,20261224,n,k,*values])))
            return [rng.getrandbits(64) for _ in range(n)]
        def side(x,link):
            ok=eligible(F,x,deg)
            selected=list(indices(ok))[:q]
            if len(selected)<q: return -1,0
            hood={i:[j for j in selected if (adj[i]>>j)&1] for i in selected}
            p=priority('faces',[x])
            def kept():
                return sum(1<<i for i in selected if all((p[i],i)<(p[j],j) for j in hood[i]))
            old=kept()
            least=old.bit_count()
            for i in selected:
                p[i]=link[i]
                new=kept()
                least=min(least,(old&new).bit_count())
                old=new
            return least,old
        it=iter(rec['solutions'])
        for label,count in zip('AB',rec['flips'],strict=True):
            if count==2000000:
                endpoints.append(dict(n=n,seed=k,end=label,moves='',dim='',steps=count))
                continue
            obs=next(it)
            x=int(obs['bits'],16)
            free=int(obs['face'],16)
            tr=profile(F,x)
            assert 0 not in tr and free.bit_count()==obs['dimension']
            assert all(hit&~free for hit in tr)
            forced={h.bit_length()-1 for h in tr if h.bit_count()==1}
            moves=[i for i in range(n) if i not in forced]
            assert len(moves)==obs['moves']
            endpoints.append(dict(n=n,seed=k,end=label,moves=len(moves),dim=free.bit_count(),steps=count))
            for i in moves:
                y=x^(1<<i)
                link=priority('link',sorted([x,y]))
                l1,I=side(x,link)
                l2,J=side(y,link)
                common=I&J&~(adj[i]|(1<<i))
                width=min(l1,l2,common.bit_count())
                if width>=s:
                    dirs=list(indices(common))[:s]
                    mask=sum(1<<j for j in dirs)
                    assert all(not(adj[j]&mask) for j in dirs)
                    # At both ends, verify each clause has a fixed true bit.
                    # This checks the entire matching, not a sampled copy.
                    assert all(hit&~mask for hit in tr) and all(hit&~mask for hit in profile(F,y))
                results.append(dict(n=n,seed=k,end=label,pivot=i+1,s=s,left=l1,right=l2,
                                    common=common.bit_count(),min_width=width,passed=int(width>=s)))
    assert len(endpoints)==8 and len(results)==827
    table('endpoints',endpoints)
    table('transport',results)
    report['transport_pass']=sum(r['passed'] for r in results)

def reference(F,a):
    forced=0
    arcs={}
    two=[]
    three=[]
    for scope,neg in F:
        hit=(a^neg)&scope
        assert hit
        if hit.bit_count()==1:
            forced|=hit
            arcs[hit]=arcs.get(hit,0)|(scope^hit)
        elif hit.bit_count()==2: two.append(scope)
        else: three.append(scope)
    return forced,arcs,two,three

def core(ref,changes):
    forced,arcs,two,three=ref
    W=changes&forced
    protected=0
    for scope in two:
        if not scope&~changes: protected|=scope&W
    def keep(mask):
        covered=protected
        for i in indices(mask): covered|=arcs[1<<i]
        return mask&covered
    K=keep(W)
    sources=(W^K).bit_count()
    while True:
        nxt=keep(K)
        if nxt==K: return W.bit_count(),K,sources
        K=nxt

def pieces(masks,n):
    # Adjacency of an already tabulated finite set of corners.
    pending=set(masks)
    groups=[]
    while pending:
        part=[min(pending)]
        pending.remove(part[0])
        for x in part:
            for i in range(n):
                y=x^(1<<i)
                if y in pending:
                    pending.remove(y)
                    part.append(y)
        groups.append(set(part))
    return groups

def census():
    cases=[]
    sizes=[]
    shells=Counter()
    tested=0
    for seed in range(631700,631712):
        obs=joint[str(seed)]
        assert obs['n']==12 and len(obs['clauses'])==50
        F=literals(obs['clauses'])
        adj,deg=geometry(12,F)
        V=[profile(F,x).count(0) for x in range(4096)]
        sol=[x for x in range(4096) if not V[x]]
        assert len(sol)==obs['solutions']
        for h in range(3):
            groups=pieces([x for x,v in enumerate(V) if v<=h],12)
            orig=next(f for f in flat['small'] if str(f['name'])==str(seed))['levels'][h]
            assert len(groups)==orig['components'] and sum(map(len,groups))==orig['vertices']
            if seed==631701 and h==0:
                a,b=obs['start'],obs['goal']
                path=obs['proofs']['B']['path']
                assert path[0]==a and path[-1]==b and all((x^y).bit_count()==1 for x,y in zip(path,path[1:]))
                assert max(V[x] for x in path)==1 and not any(a in g and b in g for g in groups)
                assert sorted((x^a).bit_count() for x in sol)==list(range(6))
                table('midpoint',[dict(distance=i,solution=x,component=next(k for k,g in enumerate(groups) if x in g),
                       route=path[i],failures=V[path[i]]) for i,x in enumerate(sorted(sol,key=lambda x:(x^a).bit_count()))])
            cases.append(dict(seed=seed,h=h,solutions=len(sol),low=sum(map(len,groups)),components=len(groups)))
            for a in sol:
                ref=reference(F,a)
                group=next(g for g in groups if a in g)
                stats={x:core(ref,a^x) for x in group}
                for x in group:
                    if not V[x]:
                        assert not any(not scope&~(a^x) for scope in ref[3])
                M=max(k.bit_count() for _,k,_ in stats.values())
                cap=2*max(deg)*ceil(log2(13))
                for j in range(1,M+1):
                    cost,x=min((u,y) for y,(w,k,u) in stats.items() if w==j)
                    assert cost<=cap
                    free=eligible(F,x,deg)
                    I=0
                    for v in indices(free):
                        if not I&adj[v]: I|=1<<v
                    size=I.bit_count()
                    sizes.append(dict(seed=seed,h=h,anchor=a,M=M,j=j,mask=x,sources=cost,cap=cap,dim=size))
                    T=I
                    while True:
                        y=x^T
                        t=T.bit_count()
                        w,_,u=stats[y]
                        assert abs(w-j)<=t and u<=cost+62*t
                        assert [v==0 for v in profile(F,x)]==[v==0 for v in profile(F,y)]
                        shells[t,u-cost]+=1
                        if not T: break
                        T=(T-1)&I
                tested+=1
    report['reference_budgets']=tested
    table('census',cases)
    table('sizes',sizes)
    table('shells',[dict(t=t,delta=u,corners=c) for (t,u),c in sorted(shells.items())])

def switches():
    rows=[]
    for d in range(1,9):
        m=3*d
        for off in range(1<<d):
            # Positive integers are literal names. The variables are disjoint.
            w=lambda i:i
            g=lambda i:m+i
            u=lambda i:2*m+i
            v=lambda i:3*m+i
            t=4*m+1
            p=lambda i:t+1+i
            r=lambda i:p(i)+d+1
            z=lambda i:r(i)+d+1
            s=lambda i:z(i)+d+1
            F=[]
            for i in range(1,m+1):
                F.extend([[-g(i),u(i),v(i)],[-w(i),w(i+1) if i<m else t,g(i)]])
            for i in range(d+1):
                disabled=i>0 and (off>>(i-1))&1
                F.extend([[-p(i),r(i),s(i)],[-p(i),w(max(i,1)),z(i) if disabled else -z(i)]])
            F=literals(F)
            ref=reference(F,0)
            x=0
            for name in [t,*range(m,0,-1),*map(r,range(d+1)),*map(z,range(d+1))]:
                x|=1<<(name-1)
                assert 0 not in profile(F,x)
            crossings=0
            for active in range(1<<d):
                y=x|(active<<p(0))
                live=active&~off
                ends=[]
                for flag in (0,1):
                    side=y|(flag<<(p(0)-1))
                    assert 0 not in profile(F,side)
                    K=core(ref,side)[1]
                    start=1 if flag else (live&-live).bit_length() if live else m+1
                    expected=((1<<m)-(1<<(start-1)))|(live<<p(0))|(flag<<(p(0)-1))
                    assert K==expected
                    ends.append(K.bit_count())
                    if not off:
                        assert core((ref[0],ref[1],[],ref[3]),side)[1]==0
                crossings+=int(ends[0]<2*d<=ends[1])
            assert crossings==2**off.bit_count()
            rows.append(dict(d=d,disabled=off,b=off.bit_count(),parallel=1<<d,crossings=crossings))
    table('switches',rows)

def normalization():
    # Exact finite sums, including repeated clauses. Independent indexings of the two laws.
    cells=[]
    for j,t,h in product([1,2,3],[0,1],[0,1]):
        def qualifies(F,a,y):
            if profile(F,y).count(0)>h: return False
            w,_,u=core(reference(F,a),a^y)
            return abs(w-j)<=t and u<=2*2*ceil(log2(4))+62*t
        lhs=0
        for i,k in product(range(8),repeat=2):
            F=[(7,i),(7,k)]
            for a in set(range(8))-{i,k}:
                lhs+=sum(qualifies(F,a,y) for y in range(8))
        conditional=0
        for d in range(4):
            conditional+=comb(3,d)*sum(qualifies([(7,i),(7,k)],0,(1<<d)-1)
                                        for i,k in product(range(1,8),repeat=2))
        left=Fr(lhs,64)
        raw=8*Fr(conditional,49)
        right=raw*Fr(7,8)**2
        assert left==right and (not left or raw!=left)
        cells.append(dict(j=j,t=t,h=h,lhs=left,rhs=right,omitted_factor=raw))
    assert any(x['lhs'] for x in cells)
    table('identity',cells)

if __name__=='__main__':
    for f in [extract,bounds,fixtures,transport,census,switches,normalization]:
        print('Checking',f.__name__,flush=True)
        f()
    report['outputs']={p.name:digest(p) for p in sorted(out.glob('*.csv'))}
    (out/'receipt.json').write_bytes((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    print('All required checks completed; see transport.csv for individual choices.',flush=True)
