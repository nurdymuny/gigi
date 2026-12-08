"""Independent vectorized reconstruction of corrected energy38 and pair masks."""
import sys
sys.dont_write_bytecode=True
import itertools,time
import numpy as np
from upstream_audit import F,J,G,allowed,read,write

def main():
    began=time.perf_counter();groups,_=allowed();ec=read(F/'energy-v2/full-census.json')['records'];jc=read(J/'local-work/full-v4/census.json')['records']
    pc=read(G/'research/candidate_evidence_fingerprint_20261207/local-work/bank-v1/census.json')['records']
    unknown={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}
    records=[];maxerror=0.;unchanged=known_count=used_count=energyqueries=0
    for qi,g in enumerate(groups):
        local=[]
        with np.load(F/'energy-v2/cache/full/queries'/f'{qi:04d}.npz',allow_pickle=False) as a,np.load(F/'cache/full/queries'/f'{qi:04d}.npz',allow_pickle=False) as old:
            ns=ec[qi]['common_spectra'];nc=len(g['pids']);strata=a['strata'].tolist();off=a['raw_energy_offsets'];vals=a['raw_energy_values'];scalar=[]
            for si in range(ns):
                vv=vals[off[si]:off[si+1]]
                scalar.append(float(vv[0]) if len(vv) and np.isfinite(vv).all() and (vv>=0).all() and (vv==vv[0]).all() else np.nan)
            scalar=np.asarray(scalar);known=np.isfinite(scalar);complete=np.array([all(isinstance(v,str) and v.strip().lower() not in unknown for v in st) for st in strata],bool)
            pairs=[(i,j) for i,j in itertools.combinations(range(ns),2) if complete[i] and complete[j] and strata[i]==strata[j]]
            epairs=[(i,j) for i,j in pairs if known[i] and known[j] and scalar[i]!=scalar[j]]
            if len(pairs)!=pc[qi]['pair_count'] or len(pairs)!=jc[qi]['pair_count']:local.append('pair_count')
            if len(epairs)!=pc[qi]['energy_pair_count'] or len(epairs)!=jc[qi]['energy_pair_count']:local.append('energy_pair_count')
            used=np.zeros(ns,bool);center=np.zeros(ns);qual=[]
            for st in sorted({tuple(s) for s in strata}):
                ix=np.array([i for i,s in enumerate(strata) if tuple(s)==st and known[i] and complete[i]],int)
                if len(ix)>=2 and np.max(scalar[ix])!=np.min(scalar[ix]):
                    used[ix]=True;center[ix]=scalar[ix]-scalar[ix].mean();qual.append(ix)
            den=float(center@center);known_count+=int(known.sum());used_count+=int(used.sum());energyqueries+=int(used.any())
            for m in ['greedy','voracity','milp','no_edges']:
                x=a[m+'_per_spectrum'];equal=np.array_equal(x,old[m+'_per_spectrum']);unchanged+=int(equal)
                if not equal:local.append(m+'_per_spectrum_changed')
                result=np.zeros((nc,38))
                if ns:
                    result[:,:12]=x.mean(axis=1);result[:,12:24]=x.std(axis=1,ddof=0)
                    if den>0:
                        numerator=np.zeros((nc,12))
                        for ix in qual:numerator+=np.sum((x[:,ix,:]-x[:,ix,:].mean(axis=1,keepdims=True))*center[ix][None,:,None],axis=1)
                        result[:,24:36]=numerator/den
                    result[:,36]=known.mean();result[:,37]=used.mean()
                error=float(np.max(abs(result-a[m]))) if nc else 0.;maxerror=max(maxerror,error)
                if error>1e-10:local.append(m+'_rich_reconstruct')
            if ec[qi]['energy_known_spectra']!=int(known.sum()) or ec[qi]['energy_slope_used_spectra']!=int(used.sum()):local.append('energy_census_counts')
        records.append({'index':qi,'failures':local,'pairs':len(pairs),'energy_pairs':len(epairs),'known_spectra':int(known.sum()),'used_spectra':int(used.sum())})
        if (qi+1)%200==0:print(f'upstream energy {qi+1}/1280',flush=True)
    write('upstream_energy_receipt.json',{'records':records,'failed_queries':sum(bool(r['failures']) for r in records),'queries':len(records),
        'known_spectra':known_count,'slope_used_spectra':used_count,'slope_eligible_queries':energyqueries,
        'unchanged_per_spectrum_arrays':unchanged,'max_rich38_error':maxerror,'compatible_pair_queries':sum(r['pairs']>0 for r in records),
        'energy_pair_queries':sum(r['energy_pairs']>0 for r in records),'elapsed_seconds':time.perf_counter()-began})

if __name__=='__main__':main()
