"""Run the frozen spin-model panel; save every policy and independent check."""
from fractions import Fraction as F
import itertools
import json
import math
from time import perf_counter

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh

from common import HERE, h_bit, h_kron, kqd, pairings, save, sha, step
from screens import EXE, controls, screen

NAMES=("CAT","FIXED","MATCH")
ARMS=("all","gershgorin","power","full")
TOL=.05


def split(n,edges):
    states=np.array([b for b in range(1<<n) if b.bit_count()==n//2])
    mask=(1<<n)-1
    lookup={int(b):i for i,b in enumerate(states)}
    reps=[int(b) for b in states if b<(mask^int(b))]
    rep_idx=[lookup[b] for b in reps]
    comp_idx=[lookup[mask^b] for b in reps]
    h=h_bit(n,edges,states.tolist())
    alternate=h_kron(n,edges)
    ref=alternate[np.ix_(states,states)]
    assert np.max(abs(ref-h))==0
    fullcomp=[lookup[mask^int(b)] for b in states]
    assert np.array_equal(h,h[np.ix_(fullcomp,fullcomp)])
    blocks={}
    for p in (+1,-1):
        pmat=np.zeros((len(states),len(reps)))
        pmat[rep_idx,np.arange(len(reps))]=1/math.sqrt(2)
        pmat[comp_idx,np.arange(len(reps))]=p/math.sqrt(2)
        block=h[np.ix_(rep_idx,rep_idx)]+p*h[np.ix_(rep_idx,comp_idx)]
        assert np.max(abs(pmat.T@pmat-np.eye(len(reps))))<1e-14
        assert np.max(abs(pmat.T@ref@pmat-block))<1e-12
        assert np.max(abs(h@pmat-pmat@block))<1e-12
        blocks[p]=(block,pmat)
    assert np.max(abs(blocks[1][1].T@blocks[-1][1]))<1e-14
    return states,reps,h,blocks


def dimer_vec(n,reps,p,matching,weights):
    signs=[-1 if weights.get(pair,0)>0 else 1 for pair in matching]
    if math.prod(signs)!=p:
        k=min(range(len(matching)),key=lambda k:(abs(weights.get(matching[k],0)),matching[k]))
        signs[k]*=-1
    amplitudes={}
    for bits in itertools.product((0,1),repeat=len(matching)):
        b=0; amp=1
        for (i,j),s,flip in zip(matching,signs,bits):
            b|=1<<(j if flip else i)
            if flip: amp*=s
        amplitudes[b]=amp
    mask=(1<<n)-1
    assert all(amplitudes[mask^b]==p*a for b,a in amplitudes.items())
    return np.array([amplitudes.get(b,0) for b in reps],dtype=np.int64),signs


def seed_data(n,reps,p,block,weights,matched):
    k=min(range(len(reps)),key=lambda k:(block[k,k],reps[k]))
    cat=np.zeros(len(reps),np.int64); cat[k]=1
    fixed=tuple((i,i+1) for i in range(0,n,2))
    f,fs=dimer_vec(n,reps,p,fixed,weights)
    m,ms=dimer_vec(n,reps,p,matched,weights)
    meta={"CAT":dict(representative=reps[k],scanned=len(reps)),
          "FIXED":dict(pairs=fixed,signs=fs),"MATCH":dict(pairs=matched,signs=ms)}
    vectors=dict(zip(NAMES,(cat,f,m)))
    u={name:F(int(v@block@v),int(v@v)) for name,v in vectors.items()}
    chosen=min(NAMES,key=lambda name:(u[name],NAMES.index(name)))
    return vectors,u,meta,chosen


def quantum(n,edges,states,proj,block,v,dt,archive_key,trotter_archive,exact_archive):
    v=np.asarray(v,dtype=float); v/=la.norm(v)
    f=np.zeros(1<<n,complex); f[states]=proj@v
    cols=[f.copy()]
    for _ in range(9): cols.append(step(cols[-1],edges,dt,5))
    full=np.column_stack(cols)
    w=proj.T@full[states,:]
    reconstructed=np.zeros_like(full); reconstructed[states,:]=proj@w
    leak=float(np.max(la.norm(full-reconstructed,axis=0)))
    norm_error=float(np.max(abs(la.norm(full,axis=0)-1)))
    assert max(leak,norm_error)<1e-10
    trotter=kqd(w,block)
    # Independent ideal evolution diagnostic; never passed into screening or seed selection.
    u=la.expm(-1j*dt*block)
    exact_col=[v.astype(complex)]
    for _ in range(9): exact_col.append(u@exact_col[-1])
    exact_small=np.column_stack(exact_col)
    exact_full=np.zeros_like(full); exact_full[states,:]=proj@exact_small
    exact_archive[archive_key]=exact_full; trotter_archive[archive_key]=full
    return dict(trotter=trotter,exact_evolution=kqd(exact_small,block),
                max_symmetry_leakage=leak,norm_error=norm_error,
                max_statevector_error=float(np.max(la.norm(full-exact_full,axis=0))))


def analyze(case,trotter_archive,exact_archive):
    start=perf_counter()
    n,edges=case["n"],case["edges"]
    states,reps,h,blocks=split(n,edges)
    weights={(i,j):x for i,j,x in edges}
    choices=list(pairings(tuple(range(n))))
    match=min(choices,key=lambda pairs:(-sum(abs(weights.get(pair,0)) for pair in pairs),pairs))
    data={p:seed_data(n,reps,p,blocks[p][0],weights,match) for p in (+1,-1)}
    incumbent=min(u[chosen] for _,u,_,chosen in data.values())
    m_upper=3*sum(abs(j) for _,_,j in edges)
    dt=math.pi/m_upper
    screens={p:screen(blocks[p][0],m_upper,incumbent) for p in (+1,-1)}
    # Run identical numerical jobs once; policies later account for jobs they need.
    jobs={}
    for p in (+1,-1):
        block,proj=blocks[p]
        vectors,us,meta,chosen=data[p]
        per_seed={}
        for name in NAMES:
            key=f"{case['id']}_{'plus' if p==1 else 'minus'}_{name}"
            per_seed[name]=quantum(n,edges,states,proj,block,vectors[name],dt,key,trotter_archive,exact_archive)
            per_seed[name].update(trial_energy=str(us[name]),trial_vector=vectors[name].tolist(),preparation=meta[name])
        jobs[p]=dict(seeds=per_seed,chosen=chosen,screen=screens[p])
    # Truth stage. Separate classical solver, no feedback into screen/quantum policies.
    all_levels=[]
    for p in (+1,-1):
        block,_=blocks[p]
        t0=perf_counter(); levels,evec=la.eigh(block); dense_time=perf_counter()-t0
        t0=perf_counter()
        rng=np.random.default_rng(20261222)
        sparse=float(eigsh(csr_matrix(block,dtype=float),k=1,which="SA",tol=1e-10,
                           v0=rng.standard_normal(len(block)),return_eigenvectors=False)[0])
        sparse_time=perf_counter()-t0
        assert abs(sparse-levels[0])<1e-8
        all_levels.extend(levels.tolist())
        stop=int(np.sum(levels-levels[0]<=1e-9))
        floor=float(levels[0]); sector=jobs[p]
        for name in NAMES:
            v=np.array(data[p][0][name],float);v/=la.norm(v)
            seed=sector["seeds"][name]
            trial=F(seed["trial_energy"])
            assert incumbent<=trial
            assert abs(seed["trotter"][0]["energy"]-float(trial))<1e-10
            assert float(trial)>=floor-1e-9
            seed["lowest_level_weight"]=float(np.sum(abs(evec[:,:stop].T@v)**2))
            for method in ("trotter","exact_evolution"):
                for row in seed[method]: row["abs_error"]=abs(row["energy"]-floor)
        sector.update(floor=floor,multiplicity=stop,sparse_floor=sparse,
                      dense_seconds=dense_time,sparse_seconds=sparse_time)
        if sector["screen"]["gershgorin_excluded"] or sector["screen"]["power_first"] is not None or sector["screen"]["christoffel_first"] is not None:
            assert sectors_strictly_above(sector,incumbent)
    assert np.max(abs(np.sort(all_levels)-la.eigvalsh(h)))<1e-9
    ground=min(x["floor"] for x in jobs.values())
    assert float(incumbent)>=ground-1e-9
    policies={}
    for arm in ARMS:
        active=[]
        for p,job in jobs.items():
            s=job["screen"]
            exclude=(arm!="all" and s["gershgorin_excluded"])
            exclude|=(arm in ("power","full") and s["power_first"] is not None)
            exclude|=(arm=="full" and s["christoffel_first"] is not None)
            if not exclude: active.append(p)
        assert len(active)>0
        estimate=min(jobs[p]["seeds"][jobs[p]["chosen"]]["trotter"][-1]["energy"] for p in active)
        assert estimate>=ground-1e-7
        policies[arm]=dict(active=active,jobs=len(active),estimate=estimate,
                           abs_error=abs(estimate-ground),within_tolerance=abs(estimate-ground)<=TOL,
                           matrix_element_proxy=2*10**2*len(active),
                           max_bond_exponentials_per_state=2*len(edges)*5*9)
    return dict(id=case["id"],n=n,edges=edges,states=states.tolist(),representatives=reps,
                matching_candidates=len(choices),incumbent=str(incumbent),dt=dt,ground=ground,
                sectors=jobs,policies=policies,wall_seconds=perf_counter()-start)


def sectors_strictly_above(sector,incumbent):
    assert sector["screen"]["pd_independent"]
    # Numeric eigensolver tolerance only corroborates the exact LDL certificate.
    return sector["floor"]>=float(incumbent)-1e-8


def summarize(rows):
    out={}
    for arm in ARMS:
        selected=[r["policies"][arm] for r in rows]
        out[arm]=dict(jobs=sum(r["jobs"] for r in selected),
                      correct_to_tolerance=sum(r["within_tolerance"] for r in selected),
                      max_abs_error=max(r["abs_error"] for r in selected),
                      matrix_elements=sum(r["matrix_element_proxy"] for r in selected))
    sectors=[s for r in rows for s in r["sectors"].values()]
    by_seed={}
    for name in NAMES:
        seeds=[s["seeds"][name] for s in sectors]
        by_seed[name]=dict(selected=sum(s["chosen"]==name for s in sectors),
                           mean_ground_weight=float(np.mean([x["lowest_level_weight"] for x in seeds])),
                           median_ground_weight=float(np.median([x["lowest_level_weight"] for x in seeds])),
                           correct_sectors=sum(x["trotter"][-1]["abs_error"]<=TOL for x in seeds),
                           mean_abs_error=float(np.mean([x["trotter"][-1]["abs_error"] for x in seeds])))
    jobs=out["all"]["jobs"]-out["full"]["jobs"]
    credit=out["power"]["jobs"]-out["full"]["jobs"]
    gain=(jobs>=12 and credit>=1 and out["full"]["correct_to_tolerance"]>=out["all"]["correct_to_tolerance"])
    timings={k:sum(s["screen"][k] for s in sectors) for k in ("native_seconds","python_moment_seconds","pd_seconds","all_screen_seconds")}
    timings.update(dense_seconds=sum(s["dense_seconds"] for s in sectors),sparse_seconds=sum(s["sparse_seconds"] for s in sectors))
    return dict(policies=out,by_seed=by_seed,hypothetical_jobs_saved=jobs,extra_full_vs_power=credit,
                signal_pass=bool(gain),all_trace_agreement=True,all_exclusions_independently_checked=True,
                timings=timings,total_native_walk_calls=sum(s["screen"]["native_calls"] for s in sectors),
                max_parity_leakage=max(x["max_symmetry_leakage"] for s in sectors for x in s["seeds"].values()),
                max_gate_approximation_error=max(x["max_statevector_error"] for s in sectors for x in s["seeds"].values()))


if __name__=="__main__":
    for name in ("baseline-receipt.json","helike-replay.json"):
        assert json.loads((HERE/name).read_text())["pass_gate"]
    panel=json.loads((HERE/"panel.json").read_text())
    assert len(panel)==24
    control_result=controls()
    print("Controls passed",flush=True)
    save("controls.json",control_result)
    rows=[]; trotter={}; exact={}
    for case in panel:
        row=analyze(case,trotter,exact); rows.append(row)
        print(row["id"],row["policies"]["full"]["jobs"],row["policies"]["full"]["abs_error"],flush=True)
    for name,archive in (("statevectors-trotter.npz",trotter),("statevectors-exact.npz",exact)):
        path=HERE/name
        if path.exists(): raise FileExistsError(path)
        np.savez_compressed(path,**archive)
    summary=summarize(rows)
    save("results.json",dict(panel_sha256=sha(HERE/"panel.json"),engine_sha256=sha(EXE),
                             controls=control_result,rows=rows,summary=summary))
    print(json.dumps(summary,indent=2),flush=True)
