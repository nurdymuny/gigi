"""Read archived results only: check table counts and draw manuscript figures.

No simulator, scoring bridge, model generator, or research runner is invoked.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'research'/'icarus-nav-confidence'
E1=ROOT/'evidence';E2=ROOT/'independent-range'/'evidence';E3=ROOT/'degraded-reference'/'evidence'
CASES={'nominal':'Nominal','gps_loss':'GPS loss','gps_bias':'North bias','gps_bias_east':'West bias'}


def manifest(e):
    lines=(e/'SHA256SUMS').read_text().splitlines()
    for line in lines:
        digest,name=line.split('  ',1)
        assert hashlib.sha256((e/name).read_bytes()).hexdigest()==digest,(e.name,name)
    return len(lines)


def csv_rows(e,name):
    with (e/name).open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def load(e):return json.loads((e/'RESULTS.json').read_text())['results']


def audit(e,kind):
    allrows=[]
    for s in load(e):
        rows=csv_rows(e,f"{s['case']}-{s['arm']}.csv")
        assert len(rows)==s['total']==115
        valid=[r for r in rows if r['error_m']!='']
        bad=[r for r in valid if float(r['error_m'])>2]
        assert len(valid)==s['matched']
        assert len(bad)==(s['hazard_counts']['2'] if kind==1 else s['hazardous'])
        for rule,result in s['rules'].items():
            assert sum(r[rule]=='True' for r in valid)==result['calls']
            bad_calls=sum(r[rule]=='True' for r in bad)
            assert bad_calls==(result['hazardous_calls']['2'] if kind==1 else result['incorrect'])
            if kind!=1:assert sum(r[rule]=='True' and float(r['error_m'])<=2 for r in valid)==result['healthy_calls']
        if kind==1:assert all(r['gigi']==r['rms'] for r in rows)
        if kind==2:assert all(r['ls']==r['certificate'] for r in rows)
        if kind==3 and s['arm'] in PRIMARY:assert all(r['ls']==r['fused'] for r in rows)
        allrows.extend(rows)
    return allrows


def joinrow(*x):return ' & '.join(str(v) for v in x)+r' \\'+'\n'


def called(s,k,kind):
    r=s['rules'][k];b=r['hazardous_calls']['2'] if kind==1 else r['incorrect']
    return f"{r['calls']}/{b}"


PRIMARY=('control','delay200','delay600','anchor20','combined')
LABELS=dict(control='Synchronous',delay200='0.2 s delay',delay600='0.6 s delay',anchor20='20 cm anchors',combined='Combined')


def tables(out):
    n=[manifest(e) for e in (E1,E2,E3)]
    counts=[len(audit(e,k)) for e,k in ((E1,1),(E2,2),(E3,3))]
    assert counts==[690,690,2415]
    print('Manifest entries:',n,'scored rows checked:',counts)
    p=load(E1);r=load(E2);d=load(E3)
    text=''
    for s in p:
        label=CASES[s['case']]+('/1 Hz' if s['arm']=='1hz' else '/native')
        text+=joinrow(label,s['hazard_counts']['2'],*(called(s,k,1) for k in ('gps_age','conventional','ablated','aware','gigi','rms')))
    (out/'pilot-rows.tex').write_text(text,encoding='ascii',newline='\n')
    text=''
    arm_labels={'honest':'honest','missing':'missing','declared_shared':'disclosed','hidden_shared':'hidden'}
    for s in r:
        text+=joinrow(CASES[s['case']]+'/'+arm_labels[s['arm']],s['hazardous'],*(called(s,k,2) for k in ('prior','conventional','ls','certificate','certificate_prior')))
    (out/'range-rows.tex').write_text(text,encoding='ascii',newline='\n')
    text='';totals={k:[0,0] for k in ('prior','speed','fused','prior_fused','ls')}
    for arm in PRIMARY:
        a=[x for x in d if x['arm']==arm];assert len(a)==3 and sum(s['healthy'] for s in a)==247 and sum(s['hazardous'] for s in a)==98
        cells=[]
        for k in totals:
            good=sum(s['rules'][k]['healthy_calls'] for s in a);bad=sum(s['rules'][k]['incorrect'] for s in a)
            totals[k][0]+=good;totals[k][1]+=bad;cells.append(f'{good}/{bad}')
        text+=joinrow(LABELS[arm],*cells)
    assert totals=={'prior':[745,400],'speed':[494,0],'fused':[1235,0],'prior_fused':[745,0],'ls':[1235,0]}
    text+=r'\midrule'+'\n'+joinrow('Total',*(f'{v[0]}/{v[1]}' for v in totals.values()))
    (out/'degraded-rows.tex').write_text(text,encoding='ascii',newline='\n')
    labels={'anchor_underdeclared':'Anchor bound understated','odom_missing':'Relative packet missing','frame_disclosed':'Shared frame disclosed','frame_hidden':'Shared frame hidden','frame_audited':'Frame independently audited','yaw_disclosed':'Yaw disclosed (nominal)'}
    text=''
    for arm in labels:
        s=next(x for x in d if x['arm']==arm);c=s['verdict_counts']['fused'];v='/'.join(str(c[k]) for k in ('certified_within','certified_outside','inconclusive','refused'))
        text+=joinrow(labels[arm],s['hazardous'],v,called(s,'fused',3),called(s,'prior_fused',3))
    (out/'control-rows.tex').write_text(text,encoding='ascii',newline='\n')
    assert sum(s['rules']['ablated']['hazardous_calls']['2'] for s in p if s['arm']=='1hz')==59
    assert sum(s['rules']['prior']['incorrect'] for s in r if s['arm']=='honest')==80
    assert sum(s['rules']['certificate']['healthy_calls'] for s in r if s['arm']=='honest')==247
    for arm,expected in [('anchor_underdeclared',17),('frame_hidden',97),('frame_audited',0)]:
        s=next(x for x in d if x['arm']==arm);assert s['checks']['fused_contains_current']['False']==expected
    misses=sum(float(x['error_m'])<=2 and x['uncompensated_verdict']=='certified_outside' for c in ('nominal','gps_bias','gps_bias_east') for x in csv_rows(E3,f'{c}-delay600.csv'))
    assert misses==238
    print('PASS primary totals, comparator ties, control counts and stale false-outside count')


def figures(out):
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.labelcolor':'#25282c','xtick.color':'#3e4248','ytick.color':'#3e4248'})
    meta={'Creator':'Davis Geometric','CreationDate':None,'ModDate':None}
    rows=csv_rows(E1,'gps_bias-native.csv');t=[float(r['elapsed']) for r in rows]
    fig,ax=plt.subplots(2,1,figsize=(6.3,3.9),height_ratios=(3,0.85),sharex=True,layout='constrained')
    for key,label,color,style in (('error_m','True error (scoring only)','#b54b32','-'),('d','GPS/report disagreement','#2576ad','-'),('w2','Residual $W_2$ shift','#45836a','--')):
        ax[0].plot(t,[float(r[key]) if r[key] else float('nan') for r in rows],label=label,color=color,ls=style,lw=1.4)
    ax[0].axhline(2,color='#64686d',ls=':',lw=1,label='2 m scoring threshold')
    ax[0].axvline(5,color='#a0a0a0',ls='--',lw=.8);ax[0].text(5.2,7.2,'GPS offset\nrequested',fontsize=7.4,ha='right',bbox=dict(fc='white',ec='none',pad=1))
    ax[0].set_ylabel('Distance (m)');ax[0].set_ylim(0,16.3);ax[0].legend(loc='lower left',bbox_to_anchor=(0,1.01),fontsize=7.4,frameon=False,ncol=2,borderaxespad=0)
    for y,k,c,label in ((1,'aware','#2576ad','ICARUS'),(0,'gigi','#45836a','ICARUS + GIGI')):
        ax[1].scatter([float(r['elapsed']) for r in rows if r[k]=='True'],[y]*sum(r[k]=='True' for r in rows),s=9,marker='s',c=c)
        ax[1].set_yticks([0,1],['ICARUS + GIGI','ICARUS']);ax[1].set_ylim(-.55,1.55)
    ax[1].set_xlabel('Command elapsed time (s)');ax[1].set_xlim(2,24.8);ax[1].set_title('Filled marks: Confident',loc='left',fontsize=8)
    fig.savefig(out/'pilot-bias.pdf',metadata=meta);plt.close(fig)

    def row(name):return next(r for r in csv_rows(E3,name+'.csv') if float(r['elapsed'])==17.2)
    def rect(ax,r,key,color,label,ls='-'):
        x0,x1,y0,y1=[z/100 for z in json.loads(r[key])]
        ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,edgecolor=color,lw=1.6,linestyle=ls,label=label))
    def marks(ax,r):
        p=(float(r['pos_north_m']),float(r['pos_east_m']));q=(float(r['true_north_m']),float(r['true_east_m']))
        ax.add_patch(Circle(p,2,fill=False,edgecolor='#a76021',lw=1,ls=':',label='2 m about report'))
        ax.plot(*p,marker='x',ms=6,color='#b05827',ls='None',label='Position report')
        ax.plot(*q,marker='.',ms=5,color='#25282c',ls='None',label='SIM truth (scoring)')
    fig,ax=plt.subplots(1,2,figsize=(6.3,2.85),gridspec_kw={'width_ratios':[1,2.1]})
    fig.subplots_adjust(left=.10,right=.99,top=.88,bottom=.25,wspace=.24)
    nominal=row('nominal-combined');h=row('gps_bias-frame_hidden');a=row('gps_bias-frame_audited')
    rect(ax[0],nominal,'speed_rectangle_cm','#5579a3','Speed enclosure','--');rect(ax[0],nominal,'fused_rectangle_cm','#45836a','Fused / audited');marks(ax[0],nominal)
    ax[0].set(xlim=(57,67),ylim=(-5,5),title='(a) Nominal delay',xlabel='North (m)',ylabel='East (m)');ax[0].set_aspect('equal')
    rect(ax[1],h,'fused_rectangle_cm','#b54b32','Hidden frame');rect(ax[1],a,'fused_rectangle_cm','#45836a','Fused / audited');marks(ax[1],h)
    ax[1].set(xlim=(61,82),ylim=(-5,5),title='(b) Shared translation: north bias',xlabel='North (m)');ax[1].set_aspect('equal');ax[1].set_yticklabels([])
    unique={}
    for a0 in ax:
        for handle,label in zip(*a0.get_legend_handles_labels()):unique.setdefault(label,handle)
    order=['Speed enclosure','Fused / audited','Hidden frame','2 m about report','Position report','SIM truth (scoring)']
    fig.legend([unique[x] for x in order],order,loc='lower center',bbox_to_anchor=(.5,.005),frameon=False,fontsize=7,ncol=3)
    fig.savefig(out/'reference-boxes.pdf',metadata=meta);plt.close(fig)
    print('PASS figures read archived CSVs only')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=HERE/'generated');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);tables(a.out);figures(a.out)
