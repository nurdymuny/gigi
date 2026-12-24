"""Exhaustive check of the face-loss bound used in the local cut lemma, on small cubes.
Claim (Harper/Bernstein edge-isoperimetry): for any set D of b corners of the d-cube with b < 2^(d/2)/d,
Q_d - D has a unique component larger than 2^(d-1), and fewer than 3b corners lie outside it (D included).
For d <= 4 the hypothesis forces b <= 0 or 1; we therefore also test the looser conclusion
'outside the giant component <= 3b' for EVERY D with b <= d-1 and record the worst ratio (exhaustive for d<=4,
random D for d=5..10)."""
import itertools, random
def comps(d, D):
    N=1<<d; seen=[False]*N; out=[]
    for s in range(N):
        if s in D or seen[s]: continue
        st=[s]; seen[s]=True; c=0
        while st:
            v=st.pop(); c+=1
            for i in range(d):
                w=v^(1<<i)
                if w not in D and not seen[w]: seen[w]=True; st.append(w)
        out.append(c)
    return out
worst={}
for d in range(2,11):
    N=1<<d; trials=[]
    for b in range(1,min(d,6)):
        if d<=4:
            for D in itertools.combinations(range(N),b): trials.append(frozenset(D))
        else:
            for _ in range(3000): trials.append(frozenset(random.sample(range(N),b)))
    w=0.0; ok=True
    for D in trials:
        cs=comps(d,D); big=max(cs) if cs else 0
        outside=N-big; b=len(D)
        if big<=N//2: ok=False
        w=max(w,outside/b)
    worst[d]=(w,ok,len(trials))
    print("d=%2d: max (corners outside giant)/b = %.3f over %d deletion sets with b<d ; giant>half always: %s"%(d,w,len(trials),ok))
