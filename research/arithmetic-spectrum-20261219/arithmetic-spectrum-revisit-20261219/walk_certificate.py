"""Independent exact arithmetic from GIGI walk counts to symmetry-block inertia."""

from collections import Counter, deque
from itertools import product
from math import comb, gcd, prod
from pathlib import Path
import csv
import hashlib
import json

ROOT=Path(__file__).resolve().parent
ENGINE=ROOT/'gigi-walk-replay'
PIN='d3468783468fab600f2e524a6681eea941d2d673e3e3ca5d3672465342a4b824'
assert hashlib.sha256((ENGINE/'src/walks.rs').read_bytes()).hexdigest()==PIN


def inv_closed(n, seeds):
    return sorted(set(seeds)|{pow(s,-1,n) for s in seeds})


def group(n):
    return [j for j in range(n) if gcd(j,n)==1]


def project_count(modulus, generators, length):
    verts=group(modulus)
    idx={u:i for i,u in enumerate(verts)}
    transitions=[[idx[v*s%modulus] for s in generators] for v in verts]
    vec=[0]*len(verts);vec[idx[1%modulus]]=1
    out=[1]
    for step in range(1,length+1):
        nxt=[0]*len(verts)
        for i,c in enumerate(vec):
            if c:
                for j in transitions[i]:
                    nxt[j]+=c
        vec=nxt
        assert sum(vec)==len(generators)**step
        out.append(vec[idx[1%modulus]])
    return out


def sign_character_support(n, primes, S):
    parity={1:0}; queue=deque([1])
    bip=True
    while queue:
        a=queue.popleft()
        for s in S:
            b=a*s%n
            if b not in parity:
                parity[b]=1-parity[a];queue.append(b)
            elif parity[b]==parity[a]:
                bip=False
    assert len(parity)==len(group(n))
    if not bip: return None
    # On a connected bipartite Cayley graph the parity map is a group
    # character: path parity adds under multiplication. Verify independently.
    for a,b in product(parity,repeat=2):
        assert parity[a*b%n] == (parity[a]^parity[b])
    mask=0
    for i,p in enumerate(primes):
        if any(sign and all(v%p2==1 for p2 in primes if p2!=p) for v,sign in parity.items()):
            mask |= 1<<i
    assert mask
    return mask


def vars_sign(coeff):
    signs=[(x>0)-(x<0) for x in coeff if x]
    return sum(a!=b for a,b in zip(signs,signs[1:]))


def poly_from_power_sums(power_sums):
    # Descending monic coefficients, exactly Newton's identities.
    coeff=[1]
    for k in range(1,len(power_sums)+1):
        numerator=-sum(coeff[k-j]*power_sums[j-1] for j in range(1,k+1))
        c,res=divmod(numerator,k)
        assert res==0
        coeff.append(c)
    return coeff


def shift_poly(desc, threshold):
    # Ascending coefficients of P(x+threshold).
    m=len(desc)-1
    out=[0]*(m+1)
    for i,c in enumerate(desc):
        exponent=m-i
        for j in range(exponent+1):
            out[j]+=c*comb(exponent,j)*threshold**(exponent-j)
    return out


def submask_pairs(mask, mods):
    return [(b,mods[b],(-1)**((mask^b).bit_count())) for b in range(len(mods)) if mask&b==b]


def main():
    data={}
    with (ENGINE/'walk-counts.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            n,b=int(r['N']),int(r['modulus']);key=(n,b)
            l,v=int(r['length']),int(r['closed_count'])
            old=data.setdefault(key,{'n':int(r['vertices']),'d':int(r['degree']),'counts':[]})
            assert l==len(old['counts']) and old['n']==int(r['vertices']) and old['d']==int(r['degree'])
            old['counts'].append(v)
    results=[]; verified_values=0
    for n,primes,seeds in [(6,[3],[5]),(30,[3,5],[7,11]),(210,[3,5,7],[11,17,19]),(2310,[3,5,7,11],[13,17,19,29])]:
        S=inv_closed(n,seeds);d=len(S);max_len=2*prod(p-2 for p in primes)
        mods=[prod(p for i,p in enumerate(primes) if mask&(1<<i)) for mask in range(1<<len(primes))]
        parity_mask=sign_character_support(n,primes,S)
        for b in mods:
            item=data[n,b];expected=project_count(b,S,max_len)
            assert item['n']==len(group(b)) and item['d']==d and item['counts']==expected
            verified_values+=len(expected)
        blocks=[]
        for mask,b in enumerate(mods):
            A=[p for i,p in enumerate(primes) if mask&(1<<i)]
            size=prod(p-2 for p in A)
            trivial=int(mask==0)+int(mask==parity_mask)
            m=size-trivial; assert m>=0
            powers=[]
            for j in range(1,m+1):
                s=sum(sign*data[n,mod]['n']*data[n,mod]['counts'][2*j] for _,mod,sign in submask_pairs(mask,mods))
                s-=trivial*d**(2*j)
                assert s>=0
                powers.append(s)
            poly=poly_from_power_sums(powers)
            shifted=shift_poly(poly,4*(d-1))
            zero=next(i for i,c in enumerate(shifted) if c)
            positive=vars_sign(shifted)
            negative=vars_sign([c*(-1)**i for i,c in enumerate(shifted)])
            assert positive+negative+zero==m
            blocks.append({'support':A,'dimension':size,'trivial':trivial,'nontrivial':m,
                           'violations':positive,'inside':negative,'boundary':zero,
                           'moments':powers,'squared_spectrum_monic_coefficients_descending':poly})
        assert sum(b['dimension'] for b in blocks)==len(group(n))
        results.append({'N':n,'degree':d,'sign_character_support_mask':parity_mask,'blocks':blocks,
                        'violations':sum(b['violations'] for b in blocks)})
        print('N',n,'blocks',len(blocks),'violations',results[-1]['violations'],flush=True)
    assert sum(len(g['blocks']) for g in results)==len(data)
    # Planted mutation of the N=30 modulo-five projection: remove one loop.
    S=inv_closed(30,[7,11]);mutant=[s for s in S if s%5!=1]
    assert project_count(5,S,2)[1]==1 and project_count(5,mutant,2)[1]==0
    assert data[30,5]['counts'][1]==1
    # Only after the character-free certificate is constructed, compare old labels.
    reference=json.loads((ROOT/'results.json').read_text())['graphs']
    for a,b in zip(results,reference,strict=True):
        assert a['N']==b['N']
        by_support={tuple(c['primes']):c for c in b['support']}
        for c in a['blocks']:
            old=by_support[tuple(c['support'])]
            assert c['dimension']==old['character_count'] and c['trivial']==old['trivial_count']
            assert c['violations']==old['violations']
            assert c['inside']+c['boundary']==c['nontrivial']-c['violations']
    print('Verified',verified_values,'projected GIGI walk counts; all support violations agree; mutation caught.',flush=True)
    out={'module_sha256':PIN,'counts_sha256':hashlib.sha256((ENGINE/'walk-counts.csv').read_bytes()).hexdigest(),
         'verified_projected_count_values':verified_values,'blocks':sum(len(g['blocks']) for g in results),
         'mutation':{'N':30,'modulus':5,'length':1,'full':1,'omitted_loop':0},
         'compare_character_counts':'exact agreement','graphs':results}
    (ROOT/'walk_certificate.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':main()
