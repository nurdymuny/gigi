"""Exact CRT character and closed-walk audit of the four pinned Cayley graphs."""

from collections import Counter, defaultdict, deque
from itertools import combinations, product
from math import gcd, lcm, prod
from pathlib import Path
import json

import flint
from flint import arb, ctx, fmpz_poly
import numpy as np
import sympy as sp

ctx.prec = 160


def bits(mask, size):
    return tuple(i for i in range(size) if mask & (1 << i))


def projected_counts(coords, orders, order):
    zero = tuple(0 for _ in orders)
    counts = {zero: 1}
    history = {}
    generators = Counter(coords)
    for step in range(1, order+1):
        next_counts = defaultdict(int)
        for a, n in counts.items():
            for s, m in generators.items():
                next_counts[tuple((x+y) % o for x,y,o in zip(a,s,orders,strict=True))] += n*m
        counts = next_counts
        if step % 2 == 0:
            history[step] = prod(orders)*counts.get(zero, 0)
        assert sum(counts.values()) == len(coords)**step
    return history


def audit(n, gen):
    primes = tuple(sp.factorint(n))
    assert prod(primes) == n
    orders = tuple(p-1 for p in primes)
    primitive = [int(sp.primitive_root(p)) for p in primes]
    tables = [{pow(g,j,p): j for j in range(p-1)} for p,g in zip(primes,primitive,strict=True)]
    assert all(len(x)==o for x,o in zip(tables,orders,strict=True))
    G = tuple(x for x in range(1,n) if gcd(x,n)==1)
    S = tuple(sorted(set(gen)|{pow(x,-1,n) for x in gen}))
    d=len(S); assert len(G)==prod(orders) and 1 not in S
    assert all(gcd(s,n)==1 and pow(s,-1,n) in S for s in S)
    index={x:i for i,x in enumerate(G)}
    adj=np.zeros((len(G),len(G)),dtype=np.int64)
    for x in G:
        for s in S:
            adj[index[x],index[x*s%n]]=1
    assert np.array_equal(adj,adj.T) and np.all(adj.sum(axis=1)==d) and not np.any(adj.diagonal())
    reach={1}; queue=deque([1]); colors={1:0}; bipartite=True
    while queue:
        a=queue.popleft()
        for s in S:
            b=a*s%n
            if b in colors:
                if colors[b]==colors[a]: bipartite=False
            else:
                colors[b]=1-colors[a]
            if b not in reach:
                reach.add(b);queue.append(b)
    assert len(reach)==len(G)
    def crt(x):
        return tuple(t[x%p] for p,t in zip(primes,tables,strict=True))
    assert len({crt(x) for x in G})==len(G)
    coords=[crt(s) for s in S]
    for g in G:
        for s,v in zip(S,coords,strict=True):
            assert crt(g*s%n)==tuple((a+b)%o for a,b,o in zip(crt(g),v,orders,strict=True))

    # Independent exact cyclotomic representation and Arb root-of-unity evaluations.
    M=lcm(*orders); cyclo=fmpz_poly.cyclotomic(M); x=fmpz_poly([0,1]); threshold=4*(d-1)
    bound=arb(threshold).sqrt()
    all_masks=range(1<<len(primes)); moments={m:{k:fmpz_poly() for k in (2,4,6)} for m in all_masks}
    projected={m:projected_counts([tuple(v[i] for i in bits(m,len(primes))) for v in coords],
                                  tuple(orders[i] for i in bits(m,len(primes))),6) for m in all_masks}
    rows=[]; trivial=Counter(); trivial_by_support=Counter(); counts=Counter(); numerical=[]
    for chi in product(*(range(o) for o in orders)):
        mask=sum(1<<i for i,v in enumerate(chi) if v)
        phases=[sum(a*b*(M//o) for a,b,o in zip(chi,s,orders,strict=True))%M for s in coords]
        pol=sum((x**k for k in phases),fmpz_poly())%cyclo
        value=sum(((2*arb.pi()*k/M).cos() for k in phases),arb(0))
        numerical.append(float(value))
        square=pol**2%cyclo; tie=(square-fmpz_poly([threshold]))%cyclo==0
        if pol==fmpz_poly([d]):
            kind='trivial +d'; trivial[kind]+=1; trivial_by_support[mask]+=1
        elif pol==fmpz_poly([-d]):
            kind='trivial -d'; trivial[kind]+=1; trivial_by_support[mask]+=1
        elif tie:
            kind='boundary'
        elif -bound<value<bound:
            kind='inside'
        elif value>bound or value<(-bound):
            kind='violation'
        else:
            raise ArithmeticError(f'unresolved comparison N={n} character={chi}: {value}')
        counts[kind]+=1
        for exponent in (2,4,6):
            moments[mask][exponent]=(moments[mask][exponent]+pol**exponent)%cyclo
        rows.append({'chi':chi,'support_mask':mask,'kind':kind,'value':str(value),'poly':str(pol),
                     'square_poly':square,'ball':value})
    assert trivial['trivial +d']==1 and trivial['trivial -d']==int(bipartite)

    # G2: direct adjacency spectrum is an independent floating cross-check.
    diagonal=np.linalg.eigvalsh(adj.astype(float)); diff=float(np.max(np.abs(diagonal-np.sort(numerical))))
    assert diff<1e-9
    nontrivial=[r for r in rows if not r['kind'].startswith('trivial')]
    if nontrivial:
        best=max(nontrivial,key=lambda r:abs(float(r['ball'])))
        for r in nontrivial:
            if r['square_poly']!=best['square_poly']:
                assert abs(r['ball'])<abs(best['ball']),(n,r,best)
        max_value=str(abs(best['ball'])); max_chi=best['chi']
        max_multiplicity=sum(r['square_poly']==best['square_poly'] for r in nontrivial)
    else:
        max_value=None;max_chi=None;max_multiplicity=0

    # G3: exact support moment sums from the projected relation counts, and compare
    # with direct character algebra (a distinct calculation).
    support=[]
    for mask in all_masks:
        subset=bits(mask,len(primes)); size=sum(r['support_mask']==mask for r in rows)
        if not size: continue
        vcount=sum(r['support_mask']==mask and r['kind']=='violation' for r in rows)
        report={'primes':[primes[i] for i in subset],'character_count':size,
                'trivial_count':trivial_by_support[mask],'violations':vcount,'moments':{}}
        for exponent in (2,4,6):
            mu=0
            for submask in all_masks:
                if submask&mask==submask:
                    sign=(-1)**(len(subset)-len(bits(submask,len(primes))))
                    mu+=sign*projected[submask][exponent]
            assert moments[mask][exponent]==fmpz_poly([mu]),(n,mask,exponent)
            measured=mu-trivial_by_support[mask]*d**exponent
            remaining=size-trivial_by_support[mask]
            assert measured>=0
            if threshold:
                Tpow=threshold**(exponent//2)
                # Each violation contributes strictly more than Tpow.
                upper=min(remaining,max(0,(measured+Tpow-1)//Tpow-1))
                assert vcount<=upper
                passes=(remaining==0 or upper==0)
            else:
                upper=0 if remaining==0 else None;passes=(remaining==0)
            report['moments'][str(exponent)]={'exact_full':mu,'without_trivial':measured,
                'max_abs_upper':str(arb(measured)**(arb(1)/exponent)) if measured else '0',
                'violation_count_upper':upper,'certifies_no_violations':passes}
        support.append(report)

    result={'N':n,'S':S,'degree':d,'n_vertices':len(G),'bipartite':bipartite,
            'counts':dict(counts),'max_nontrivial_abs':max_value,'max_abs_character':max_chi,
            'max_abs_multiplicity':max_multiplicity,'adjacency_float_max_error':diff,'support':support,
            'characters':[{k:v for k,v in r.items() if k not in ('ball','square_poly')} for r in rows]}
    if n==2310:
        quad=tuple((o//2 if p==11 else 0) for p,o in zip(primes,orders,strict=True))
        assert next(r for r in rows if r['chi']==quad)['kind']=='trivial -d'
    print(n,d,len(G),bipartite,dict(counts),max_value,'cross-check',diff,flush=True)
    return result


def planted():
    pos1=[(1,1),(2,2),(1,0),(0,1)];pos2=[(1,2),(2,1),(1,0),(0,1)]
    lifted=lambda pos: sorted({(a%7,b%7) for a,b in pos}|{((-a)%7,(-b)%7) for a,b in pos})
    s1,s2=lifted(pos1),lifted(pos2)
    marg=lambda S:[Counter(s[j] for s in S) for j in (0,1)]
    assert len(s1)==len(s2)==8 and (0,0) not in s1+s2 and marg(s1)==marg(s2)
    assert all((1,0) in S and (0,1) in S for S in [s1,s2])
    roots=lambda S: sum(((2*arb.pi()*(a-b)/7).cos() for a,b in S),arb(0))
    a,b=roots(s1),roots(s2);bound=2*arb(7).sqrt()
    assert a>bound and abs(b)<bound
    assert (a-(4+4*(2*arb.pi()/7).cos())).contains(0)
    assert (b-8*(2*arb.pi()/7).cos()).contains(0)
    print('planted control',a,b,bound,flush=True)
    return {'S1':s1,'S2':s2,'marginals':[dict(m) for m in marg(s1)],'chi':[1,-1],
            'mu1':str(a),'mu2':str(b),'threshold':str(bound)}


if __name__=='__main__':
    graphs=[audit(n,g) for n,g in [(6,[5]),(30,[7,11]),(210,[11,17,19]),(2310,[13,17,19,29])]]
    control=planted()
    scores={'P1_counts': [g['counts'].get('violation',0) for g in graphs],
            'P1_24': graphs[-1]['counts'].get('violation',0)==24,
            'G0_G4': 'passed; no unresolved interval comparisons'}
    Path(__file__).with_name('results.json').write_text(json.dumps({'flint':flint.__version__,'sympy':sp.__version__,
         'numpy':np.__version__,'precision_bits':ctx.prec,'graphs':graphs,'control':control,'scores':scores},indent=2)+'\n',encoding='utf-8')
