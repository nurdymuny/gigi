"""Native replay, exact independent arithmetic and isolated score ledger."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess
from degrade import CASES,arms,load,get_parent,verify_parent
from exact_reference import reference,compare,in_box,validate_measurement
from score import infer,independent_class,independent_w2

RULES=('prior','conventional','ls','speed','fused','prior_fused','uncompensated','ls_prior')
BOXES=('speed','fused','uncompensated')


def prior_records(source,exe):
    nominal,_=get_parent(source,'nominal')
    ref=[r['d'] for r in nominal if 2<=r['elapsed']<5 and r['d'] is not None]
    results={}
    for case in CASES:
        obs,_=get_parent(source,case)
        if exe is None:
            values=[];inputs=[]
            for r in obs:
                d,a,f,w=(r[k] for k in ('d','age','frequency','recent'))
                inputs.append(dict(d=d,age=a,frequency=f,recent=w,reference=ref))
                values.append(dict(aware=independent_class(d,a,f,True),w2=None if d is None or len(w)<5 or len(ref)<5 else independent_w2(w,ref)))
            pin=hashlib.sha256(''.join(json.dumps(x,allow_nan=False)+'\n' for x in inputs).encode()).hexdigest()
        else:values,pin=infer(obs,ref,exe)
        out=[o['aware']=='confident' and o['w2'] is not None and o['w2']<=1 for o in values]
        archived=json.loads((source/'RESULTS.json').read_text())
        expect=next(r for r in archived['results'] if r['case']==case and r['arm']=='honest')
        assert expect['prior_input_sha256']==pin
        with (source/f'{case}-honest.csv').open(newline='',encoding='utf-8') as f:
            previous=list(csv.DictReader(f))
        assert [str(x) for x in out[10:]]==[r['prior'] for r in previous]
        results[case]=(out,pin)
    return results


def decisions(packets,prior,exe):
    raw=''.join(json.dumps(x['request'],sort_keys=True,allow_nan=False)+'\n' for x in packets)
    if exe is None:values=[reference(p['request']) for p in packets]
    else: values=[json.loads(line) for line in subprocess.run([str(exe)],input=raw,text=True,capture_output=True,check=True).stdout.splitlines()]
    assert len(values)==len(packets)==len(prior)
    out=[]
    for p,a,v in zip(packets,prior,values):
        compare(v,reference(p['request']))
        flags={k:v[k]['verdict']=='certified_within' for k in BOXES}
        out.append(dict(prior=a,conventional=p['nav']['conventional'],ls=v['ls_call'],ls_prior=a and v['ls_call'],prior_fused=a and flags['fused'],**flags,witness=v))
    return out,hashlib.sha256(raw.encode()).hexdigest()


def score_rows(packets,truth,values,validate=True):
    rows=[]
    for p,t,v in zip(packets,truth,values):
        q=p['request'];nav=p['nav'];w=v['witness'];i=nav['i'];assert i==t['i'] and nav['sample_us']==t['sample_us']
        pos=nav['p_xy_m'];real=t['true_xy_m'];error=None if pos is None or real is None else math.dist(pos,real)
        checks=validate_measurement(q,t) if validate else {}
        acquisition=in_box(w['acquisition_ref_cm'],t['source_ref_mm'])
        box_current={k:in_box(w[k]['rectangle_cm'],t['current_mm']) for k in BOXES}
        world_acq=in_box(w['uncompensated']['rectangle_cm'],t['acq_mm'])
        if validate:
            if checks['nominal_range_valid'] and acquisition is not None: assert acquisition
            assumptions=checks['anchor_bound_valid'] and checks['frame_bound_valid'] and checks['clock_bound_valid'] and checks['endpoint_speed_valid'] and not(checks['odom_bound_valid'] is False)
            if assumptions and world_acq is not None: assert world_acq
            if assumptions and error is not None:
                assert math.dist([z/1000 for z in t['current_mm']],real)+math.dist([z/100 for z in q['p_cm']],pos)<.01
                for k in ('speed','fused'):
                    if box_current[k] is not None:assert box_current[k]
                    if w[k]['verdict']=='certified_within':assert error<=2
                    if w[k]['verdict']=='certified_outside':assert error>2
        if i<10:continue
        cf=w['ls_center_fraction'];center=None if cf is None else json.dumps([str(F(cf[k],cf[k+1])) for k in (0,2)])
        row=dict(i=i,elapsed=nav['elapsed'],sample_us=nav['sample_us'],acquisition_index=p['acquisition_index'],error_m=error,
            true_north_m=None if real is None else real[0],true_east_m=None if real is None else real[1],pos_north_m=None if pos is None else pos[0],pos_east_m=None if pos is None else pos[1],
            true_age_us=t['true_age_us'],age_report_us=q['age_report_us'],clock_bound_us=q['clock_bound_us'],age_upper_us=w['age_upper_us'],speed_reach_cm=w['speed_reach_cm'],
            anchor_bound_cm=q['anchor_bound_cm'],frame_trusted=q['frame_trusted'],translation_only=q['translation_only'],frame_offset_cm=json.dumps(q['frame_offset_cm']),frame_bound_cm=q['frame_bound_cm'],
            survey_error_cm=max(abs(a-b) for a,b in zip(t['frame_true_cm'],q['frame_offset_cm'])),odom_mode=w['odom_mode'],ls_center=center,
            ref_acq_contains=acquisition,world_acq_contains=world_acq,**checks)
        row.update({f'{k}_{field}':(json.dumps(w[k][field]) if field=='rectangle_cm' and w[k][field] is not None else w[k][field]) for k in BOXES for field in ('verdict','reason','rectangle_cm','min_sq_cm','max_sq_cm')})
        row.update({f'{k}_contains_current':b for k,b in box_current.items()})
        row.update({k:v[k] for k in RULES});rows.append(row)
    return rows


def summary(rows):
    good=[r for r in rows if r['error_m'] is not None and r['error_m']<=2];bad=[r for r in rows if r['error_m'] is not None and r['error_m']>2];valid=good+bad
    errors=sorted(r['error_m'] for r in valid);prior_good=[r for r in good if r['prior']]
    out=dict(total=len(rows),matched=len(valid),invalid=len(rows)-len(valid),healthy=len(good),hazardous=len(bad),prior_healthy=len(prior_good),
        median_error_m=statistics.median(errors) if errors else None,p95_error_m=errors[math.ceil(.95*len(errors))-1] if errors else None,max_error_m=max(errors,default=None),
        age_min_us=min((r['true_age_us'] for r in rows if r['true_age_us'] is not None),default=None),age_max_us=max((r['true_age_us'] for r in rows if r['true_age_us'] is not None),default=None),
        max_survey_error_cm=max(r['survey_error_cm'] for r in rows),max_reach_cm=max((r['speed_reach_cm'] for r in rows if r['speed_reach_cm'] is not None),default=None),
        checks={k:{str(v):sum(r[k] is v for r in rows) for v in (True,False,None)} for k in ('anchor_bound_valid','frame_bound_valid','clock_bound_valid','endpoint_speed_valid','odom_bound_valid','physical_range_valid','nominal_range_valid','ref_acq_contains','world_acq_contains','speed_contains_current','fused_contains_current','uncompensated_contains_current')},
        verdict_counts={k:{v:sum(r[k+'_verdict']==v for r in rows) for v in ('certified_within','certified_outside','inconclusive','refused')} for k in BOXES},
        speed_fused_disagreements=sum(r['speed']!=r['fused'] for r in rows),ls_fused_disagreements=sum(r['ls']!=r['fused'] for r in rows),rules={})
    for k in RULES:
        g=sum(r[k] for r in good);b=sum(r[k] for r in bad);retained=sum(r[k] for r in prior_good)
        out['rules'][k]=dict(calls=g+b,incorrect=b,healthy_calls=g,healthy_abstentions=len(good)-g,healthy_coverage=g/len(good) if good else None,prior_healthy_retained=retained,prior_healthy_retention=retained/len(prior_good) if prior_good else None,
            hazardous_calls_at_threshold={str(t):sum(r[k] and r['error_m']>t for r in valid) for t in (1,2,3)},first_hazardous_call_s=min((r['elapsed'] for r in bad if r[k]),default=None),max_accepted_error_m=max((r['error_m'] for r in valid if r[k]),default=None))
    return out


def run(source,evidence,dest,prior_exe=None,witness_exe=None):
    verify_parent(source);dest.mkdir(parents=True,exist_ok=True);prior=prior_records(source,prior_exe);results=[]
    for case in CASES:
        calls,prior_pin=prior[case]
        for arm in arms(case):
            stem=f'{case}-{arm}';packets=load(evidence/f'{stem}-observations.json.gz');truth=load(evidence/f'{stem}-truth.json.gz')
            assert len(packets)==len(truth)==125
            values,pin=decisions(packets,calls,witness_exe);rows=score_rows(packets,truth,values)
            mutated=[dict(t,true_xy_m=None if t['true_xy_m'] is None else [t['true_xy_m'][0]+90,t['true_xy_m'][1]]) for t in truth]
            shifted=score_rows(packets,mutated,values,validate=False)
            assert [tuple(r[k] for k in RULES) for r in shifted]==[tuple(r[k] for k in RULES) for r in rows]
            assert any(a['error_m']!=b['error_m'] for a,b in zip(rows,shifted))
            s=summary(rows);s.update(case=case,arm=arm,prior_input_sha256=prior_pin,witness_input_sha256=pin);results.append(s)
            with (dest/f'{stem}.csv').open('w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
            print(stem,s['matched'],s['hazardous'],[(k,x['calls'],x['incorrect'],x['healthy_calls']) for k,x in s['rules'].items()])
    (dest/'RESULTS.json').write_text(json.dumps(dict(results=results),indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('evidence',type=Path);p.add_argument('dest',type=Path);p.add_argument('--prior',type=Path);p.add_argument('--witness',type=Path);a=p.parse_args()
    if bool(a.prior)!=bool(a.witness):p.error('provide both native executables or neither for exact scalar replay')
    run(a.source,a.evidence,a.dest,a.prior,a.witness)
