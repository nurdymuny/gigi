"""Independent clausewise and exact polynomial checks. No eigensolver."""
from itertools import combinations


def polynomial(F,x,pivot,free):
    # r = 1 - sign * spin. 64E = sum (r0*r1*r2)^2.
    # Hessian entries are differentiated in spin coordinates.
    energy = 0
    H = {}
    for c in F:
        v = [abs(l)-1 for l in c]
        s = [1 if l>0 else -1 for l in c]
        r = [1 if (free|pivot)>>i&1 else 1-t*(2*(x>>i&1)-1)
             for i,t in zip(v,s)]
        energy += (r[0]*r[1]*r[2])**2
        for j,k in combinations(range(3),2):
            i = 3-j-k
            a,b = sorted((v[j],v[k]))
            entry = 4*s[j]*s[k]*r[j]*r[k]*r[i]**2
            if entry:
                H[a,b] = H.get((a,b),0)+entry
            if free>>v[i]&1:
                assert 2*(r[j]*r[k])**2==0
    assert all(not value or not (free>>i&1 or free>>j&1) for (i,j),value in H.items())
    return energy,{k:v for k,v in H.items() if v}


def failed(F,x):
    return [i for i,c in enumerate(F) if not any((x>>(abs(l)-1)&1)==(l>0) for l in c)]


def check(F,x,pivot,free):
    assert not pivot&free
    for c in F:
        if not any(free>>(abs(l)-1)&1 for l in c):
            continue
        assert any(not ((free|pivot)>>(abs(l)-1)&1) and
                   (x>>(abs(l)-1)&1)==(l>0) for l in c)
    for q in (0,pivot) if pivot else (0,):
        assert failed(F,x^q)==failed(F,x^q^free)
    for q in (0,pivot) if pivot else (0,):
        assert polynomial(F,x,q,0)==polynomial(F,x,q,free)


def controls():
    F = [(1,2,3)]
    assert not failed(F,7) and failed(F,0)==[0]
    assert polynomial(F,7,0,0)[0]==0
    try:
        check(F,7,0,7)
    except AssertionError:
        pass
    else:
        raise AssertionError("invalid face accepted")
    # Evaluate the mutated energy separately from the free-column test.
    assert polynomial(F,7,7,0)[0]==1
    assert polynomial(F,0,0,0)[0]==64
    check(F,7,0,3)
