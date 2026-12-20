"""Build an offline teaching page from the three archived evidence sets.

This only serializes saved fields and summary counts. It never invokes a
flight, observation generator, score evaluator, or research bridge.
"""
import csv
import hashlib
import json
from pathlib import Path
from flight_data import pack_flight

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]/'research'/'icarus-nav-confidence'
E1=ROOT/'evidence'; E2=ROOT/'independent-range'/'evidence'; E3=ROOT/'degraded-reference'/'evidence'
CASES={'nominal':'Nominal flight','gps_loss':'GPS loss','gps_bias':'+15 m north GPS','gps_bias_east':'12 m west GPS'}
ARMS={'native':'Native reports','1hz':'1 Hz reports','honest':'Independent ranges','missing':'Ranges missing','declared_shared':'Shared frame disclosed','hidden_shared':'Shared frame hidden','control':'Synchronous reference','delay200':'0.2 s delay','delay600':'0.6 s delay','anchor20':'20 cm anchor error','combined':'Delay + anchors + clock','anchor_underdeclared':'Anchor error understated','odom_missing':'Relative observation missing','frame_disclosed':'Shared frame disclosed','frame_hidden':'Shared frame hidden','frame_audited':'Shared frame audited','yaw_disclosed':'Rotation disclosed'}


def summary(e):
    for line in (e/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1)
        assert hashlib.sha256((e/name).read_bytes()).hexdigest()==digest,name
    return json.loads((e/'RESULTS.json').read_text())['results']


def parse(r,k):
    value=r[k]
    if value=='':return None
    if value in ('True','False'):return value=='True'
    if value.startswith('['):return json.loads(value)
    try:return float(value) if any(c in value for c in '.eE') else int(value)
    except ValueError:return value


PILOT={'t':'elapsed','e':'error_m','d':'d','w':'w2','rms':'rms_shift','age':'age','f':'frequency','gps':'gps_ok','sp':'sp','ic':'aware','prior':'gigi','base':'ablated','conv':'conventional','limited':'limited'}
RANGE={'t':'elapsed','e':'error_m','x':'true_north_m','y':'true_east_m','px':'pos_north_m','py':'pos_east_m','d':'gps_disagreement_m','w':'prior_w2','sp':'sp','r0':'range0_cm','r1':'range1_cm','r2':'range2_cm','r3':'range3_cm','trust':'independent','box':'rectangle_cm','lo':'lower_sq_cm','hi':'upper_sq_cm','verdict':'verdict','reason':'reason','prior':'prior','ls':'ls','both':'certificate_prior','annuli':'true_in_annuli'}
DEGRADED={'t':'elapsed','e':'error_m','x':'true_north_m','y':'true_east_m','px':'pos_north_m','py':'pos_east_m','age':'true_age_us','reported':'age_report_us','upper':'age_upper_us','clock':'clock_bound_us','reach':'speed_reach_cm','anchor':'anchor_bound_cm','offset':'frame_offset_cm','frame':'frame_bound_cm','trust':'frame_trusted','translation':'translation_only','odom':'odom_mode','fbox':'fused_rectangle_cm','flo':'fused_min_sq_cm','fhi':'fused_max_sq_cm','fv':'fused_verdict','fr':'fused_reason','sbox':'speed_rectangle_cm','slo':'speed_min_sq_cm','shi':'speed_max_sq_cm','sv':'speed_verdict','ubox':'uncompensated_rectangle_cm','uv':'uncompensated_verdict','prior':'prior','ls':'ls','both':'prior_fused','contained':'fused_contains_current','anchorok':'anchor_bound_valid','frameok':'frame_bound_valid'}


def pack(e,keys,kind):
    records=[]
    for s in summary(e):
        with (e/f"{s['case']}-{s['arm']}.csv").open(newline='',encoding='utf-8') as f:raw=list(csv.DictReader(f))
        assert len(raw)==115
        rows=[[parse(r,key) for key in keys.values()] for r in raw]
        rules={k:{'calls':v['calls'],'bad':v['hazardous_calls']['2'] if kind=='pilot' else v['incorrect']} for k,v in s['rules'].items()}
        for v in rules.values():v['good']=v['calls']-v['bad']
        records.append(dict(id=f"{s['case']}-{s['arm']}",case=s['case'],arm=s['arm'],label=CASES[s['case']],armLabel=ARMS[s['arm']],n=s['matched'],hazards=s['hazard_counts']['2'] if kind=='pilot' else s['hazardous'],rules=rules,rows=rows))
    return dict(keys=list(keys.keys()),sets=records)


def build():
    data={'pilot':pack(E1,PILOT,'pilot'),'range':pack(E2,RANGE,'range'),'degraded':pack(E3,DEGRADED,'degraded')}
    groups=[]
    for arm in ('control','delay200','delay600','anchor20','combined'):
        sets=[s for s in data['degraded']['sets'] if s['arm']==arm]
        totals={k:{v:sum(s['rules'][k][v] for s in sets) for v in ('good','bad')} for k in ('prior','speed','fused','prior_fused','ls')}
        assert totals['fused']=={'good':247,'bad':0} and totals['prior_fused']=={'good':149,'bad':0}
        groups.append(dict(label=ARMS[arm],totals=totals))
    data['coverage']=groups
    data['flight']=pack_flight(E1,E2,E3)
    assert [sum(s['n'] for s in data[k]['sets']) for k in ('pilot','range','degraded')]==[690,690,2415]
    text=(HERE/'template.html').read_text(encoding='utf-8')
    payload=json.dumps(data,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    three=(HERE/'vendor'/'three.min.js').read_bytes()
    assert hashlib.sha256(three).hexdigest()=='170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa'
    assert b'</script' not in three.lower()
    for mark,value in (('/*COMPANION_STYLE*/',(HERE/'style.css').read_text(encoding='utf-8')),('/*COMPANION_DATA*/','const ARCHIVE='+payload+';'),('/*COMPANION_SCRIPT*/',(HERE/'app.js').read_text(encoding='utf-8')),('/*THREE_LIBRARY*/',three.decode('utf-8')),('/*FLIGHT_SCRIPT*/',(HERE/'flight.js').read_text(encoding='utf-8'))):
        assert text.count(mark)==1; text=text.replace(mark,value)
    target=HERE.parent/'visualization.html'
    target.write_text(text,encoding='utf-8',newline='\n')
    print(f'PASS 3795 archived rows and all primary coverage totals; offline page {target.stat().st_size} bytes')


if __name__=='__main__':build()
