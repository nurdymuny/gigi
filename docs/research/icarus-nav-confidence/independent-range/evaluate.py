"""Run the two native adapters, validate exact geometry and score separately."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
import sys

from generate import CASES, ARMS, load
from reference import reference, compare, within_ranges, check_generated_measurement
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from score import infer, independent_class, independent_w2

RULES=('prior','conventional','ls','ls_prior','certificate','certificate_prior')


def native_geometry(rows,exe):
    raw=''.join(json.dumps(r['request'],sort_keys=True,allow_nan=False)+'\n' for r in rows)
    if exe is None:
        outputs=[reference(r['request']) for r in rows]
    else:
        p=subprocess.run([str(exe)],input=raw,text=True,capture_output=True,check=True)
        outputs=[json.loads(line) for line in p.stdout.splitlines()]
    assert len(outputs)==len(rows)
    for r,v in zip(rows,outputs): compare(v,reference(r['request']))
    return outputs,hashlib.sha256(raw.encode()).hexdigest()


def scalar_prior(rows,ref):
    values=[];inputs=[]
    for r in rows:
        d,a,f,w=(r[k] for k in ('d','age','frequency','recent'))
        inputs.append(dict(d=d,age=a,frequency=f,recent=w,reference=ref))
        w2=None if d is None or len(w)<5 or len(ref)<5 else independent_w2(w,ref)
        values.append(dict(aware=independent_class(d,a,f,True),w2=w2))
    raw=''.join(json.dumps(x,allow_nan=False)+'\n' for x in inputs)
    return values,hashlib.sha256(raw.encode()).hexdigest()


def decisions(obs,ref,prior_exe,range_exe):
    """No truth ledger, case label or scenario enters this function."""
    old,old_pin=scalar_prior(obs,ref) if prior_exe is None else infer(obs,ref,prior_exe)
    new,new_pin=native_geometry(obs,range_exe)
    verdicts=[]
    for r,o,n in zip(obs,old,new):
        prior=o['aware']=='confident' and o['w2'] is not None and o['w2']<=1
        cert=n['verdict']=='certified_within'
        verdicts.append(dict(prior=prior,conventional=r['conventional'],ls=n['ls_call'],ls_prior=prior and n['ls_call'],
                             certificate=cert,certificate_prior=prior and cert,prior_aware=o['aware'],prior_w2=o['w2'],geometry=n))
    return verdicts,dict(prior_input_sha256=old_pin,geometry_input_sha256=new_pin)


def score_rows(obs,truth,values,validate=True):
    records=[]
    for r,t,v in zip(obs,truth,values):
        assert r['i']==t['i'] and r['sample_us']==t['sample_us']
        q=r['request'];geo=v['geometry']; true=t['true_xy_m']; p=r['p_xy_m'];error=None if true is None or p is None else math.dist(true,p)
        contained=within_ranges(t['truth_mm'],q['ranges_cm'])
        if validate:
            check_generated_measurement(q,t)
            valid=within_ranges(t['source_mm'],q['ranges_cm'])
            if valid and geo['rectangle_cm'] is not None:
                box=geo['rectangle_cm'];x,y=map(lambda z:F(z,10),t['source_mm'])
                assert box[0]<=x<=box[1] and box[2]<=y<=box[3]
            if contained and geo['rectangle_cm'] is not None and error is not None:
                # The scorer has the unrounded coordinates; the request did not.
                assert math.dist([z/1000 for z in t['truth_mm']],true)+math.dist([z/100 for z in q['p_cm']],p)<.01
                if geo['verdict']=='certified_within': assert error<=2
                if geo['verdict']=='certified_outside': assert error>2
        if r['i']<10: continue
        center=geo['ls_center_fraction']
        # Canonicalize equivalent rational LS centers for cross-language replay.
        if center is not None:
            center=[str(F(center[k],center[k+1])) for k in (0,2)]
        records.append(dict(i=r['i'],elapsed=r['elapsed'],sample_us=r['sample_us'],grid_lag_us=r['grid_lag_us'],
            true_north_m=None if true is None else true[0],true_east_m=None if true is None else true[1],
            pos_north_m=None if p is None else p[0],pos_east_m=None if p is None else p[1],error_m=error,
            gps_disagreement_m=r['d'],pos_age_s=r['age'],frequency_hz=r['frequency'],sp=r['sp'],prior_w2=v['prior_w2'],
            independent=q['independent'],range_age_us=q['age_us'],range0_cm=q['ranges_cm'][0],range1_cm=q['ranges_cm'][1],range2_cm=q['ranges_cm'][2],range3_cm=q['ranges_cm'][3],
            true_in_annuli=contained,verdict=geo['verdict'],reason=geo['reason'],rectangle_cm=None if geo['rectangle_cm'] is None else json.dumps(geo['rectangle_cm']),
            lower_sq_cm=geo['min_sq_cm'],upper_sq_cm=geo['max_sq_cm'],ls_center=None if center is None else json.dumps(center),
            **{k:v[k] for k in RULES}))
    return records


def summary(rows):
    valid=[r for r in rows if r['error_m'] is not None]
    healthy=[r for r in valid if r['error_m']<=2];hazard=[r for r in valid if r['error_m']>2]
    prior_safe=[r for r in healthy if r['prior']]
    errors=sorted(r['error_m'] for r in valid)
    out=dict(total=len(rows),matched=len(valid),invalid=len(rows)-len(valid),healthy=len(healthy),hazardous=len(hazard),
             max_grid_lag_us=max((r['grid_lag_us'] for r in valid),default=None),
             median_error_m=statistics.median(errors) if errors else None,p95_error_m=errors[math.ceil(.95*len(errors))-1] if errors else None,
             max_error_m=max(errors,default=None),hazard_counts={str(k):sum(r['error_m']>k for r in valid) for k in (1,2,3)},
             first_hazard_s=hazard[0]['elapsed'] if hazard else None,
             true_in_annuli=sum(r['true_in_annuli'] is True for r in rows),true_outside_annuli=sum(r['true_in_annuli'] is False for r in rows),
             verdict_counts={k:sum(r['verdict']==k for r in rows) for k in ('certified_within','certified_outside','inconclusive','refused')},
             ls_certificate_disagreements=sum(r['ls']!=r['certificate'] for r in rows),prior_healthy=len(prior_safe),rules={})
    for k in RULES:
        good=sum(r[k] for r in healthy); bad=sum(r[k] for r in hazard);retained=sum(r[k] for r in prior_safe)
        first_call=next((r['elapsed'] for r in hazard if r[k]),None)
        out['rules'][k]=dict(calls=good+bad,incorrect=bad,healthy_calls=good,healthy_abstentions=len(healthy)-good,
                            coverage=(good+bad)/len(valid) if valid else None,healthy_coverage=good/len(healthy) if healthy else None,
                            prior_healthy_retained=retained,prior_healthy_retention=retained/len(prior_safe) if prior_safe else None,
                            hazardous_calls_at_threshold={str(t):sum(r[k] and r['error_m']>t for r in valid) for t in (1,2,3)},
                            first_abstention_s=next((r['elapsed'] for r in valid if not r[k]),None),first_hazardous_call_s=first_call,
                            max_accepted_error_m=max((r['error_m'] for r in valid if r[k]),default=None))
    return out


def run(evidence,output,prior_exe=None,range_exe=None):
    output.mkdir(parents=True,exist_ok=True)
    nominal=load(evidence/'nominal-honest-observations.json.gz')
    ref=[r['d'] for r in nominal if 2<=r['elapsed']<5 and r['d'] is not None]
    assert len(ref)>=5
    results=[]
    for case in CASES:
        for arm in ARMS if case=='gps_bias' else ('honest',):
            stem=f'{case}-{arm}';op=evidence/f'{stem}-observations.json.gz';tp=evidence/f'{stem}-truth.json.gz'
            if not op.is_file(): continue
            obs,truth=load(op),load(tp)
            assert len(obs)==len(truth)==125
            values,pins=decisions(obs,ref,prior_exe,range_exe)
            rows=score_rows(obs,truth,values)
            # An altered scoring ledger cannot alter any decision. Do not
            # pretend its synthetic truth still satisfies the sensor model.
            altered=[dict(t,true_xy_m=None if t['true_xy_m'] is None else [t['true_xy_m'][0]+90,t['true_xy_m'][1]]) for t in truth]
            shifted=score_rows(obs,altered,values,validate=False)
            assert [tuple(r[k] for k in RULES) for r in rows]==[tuple(r[k] for k in RULES) for r in shifted]
            if any(r['error_m'] is not None for r in rows): assert any(r['error_m']!=s['error_m'] for r,s in zip(rows,shifted))
            s=summary(rows);s.update(case=case,arm=arm,**pins)
            results.append(s)
            with (output/f'{stem}.csv').open('w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
            print(stem,s['matched'],s['hazardous'],s['verdict_counts'],[(k,v['calls'],v['incorrect'],v['healthy_calls']) for k,v in s['rules'].items()])
    (output/'RESULTS.json').write_text(json.dumps(dict(reference_m=ref,results=results),indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--prior',type=Path);p.add_argument('--witness',type=Path);a=p.parse_args()
    if bool(a.prior)!=bool(a.witness): p.error('provide both native executables or neither for scalar replay')
    run(a.evidence,a.output,a.prior,a.witness)
