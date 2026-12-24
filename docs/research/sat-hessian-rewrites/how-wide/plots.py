"""Create vector data figures solely from the verified CSV files. No simulation."""
from pathlib import Path
import csv, hashlib, json
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from collections import Counter

root=Path(__file__).resolve().parent
where=root/'figures'
where.mkdir(exist_ok=True)
hashes=json.loads((root/'data/receipt.json').read_text())['outputs']
def data(name):
    p=root/'data'/(name+'.csv')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[p.name]
    with p.open() as f: return list(csv.DictReader(f))
B='#1A5F9A'
G='#00755E'
R='#B4481D'
K='#202A32'
M='#52616C'
L='#DEE4E8'
A='#F0F5F8'
mpl.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','text.color':K,
                     'pdf.fonttype':42,'mathtext.fontset':'dejavusans','axes.unicode_minus':False})
def canvas(h):
    f=plt.figure(figsize=(6.48,h))
    ax=f.add_axes([0,0,1,1])
    ax.set(xlim=(0,648),ylim=(h*100,0))
    ax.axis('off')
    return ax
def lab(x,y,t,col=K,fs=8.6,a='left',bold=False,**kw):
    ax.text(x,y,str(t),fontsize=fs,ha=a,va='center',color=col,weight='bold' if bold else 'normal',**kw)
def line(x,y,X,Y,c=L,lw=1,**kw):
    ax.plot([x,X],[y,Y],color=c,lw=lw,solid_capstyle='round',**kw)
def mark(x,y,col,shape='o',s=5.6,**kw):
    ax.plot(x,y,marker=shape,ms=s,mfc=col,mec='white',mew=.65,ls='',**kw)
def rect(x,y,w,h,col):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=col,linewidth=0))
def save(name):
    plt.savefig(where/(name+'.pdf'),metadata={'CreationDate':None,'ModDate':None,'Creator':'Davis Geometric','Title':name})
    plt.close()

# Each blue edge here is checked from the masks, not inferred from the ordering.
rows=data('midpoint')
ax=canvas(2.08)
lab(4,13,'Distance from 3481',K,8.6,bold=True)
line(4,29,644,29)
def px(i): return 189+i*83
for i in range(6):
    lab(px(i),13,i,M,9,'center',True)
    line(px(i),35,px(i),186,L,.55)
for key,y,title,caption in [('solution',60,'All six solutions','Allowed failures: 0'),('route',141,'Recorded route','Allowed failures: 1')]:
    lab(4,y-4,title,K,9,bold=True)
    lab(4,y+15,caption,M,8)
    for i,u in enumerate(rows):
        v=int(u[key])
        for j in range(i):
            if (int(rows[j][key])^v).bit_count()==1:
                line(px(j)+24,y,px(i)-24,y,B,1.8)
        bad=key=='route' and int(u['failures'])
        col=R if bad else (G if i==5 else B)
        lab(px(i),y,v,col,9.6,'center',True,bbox=dict(boxstyle='round,pad=.29',fc='white',ec=col,lw=1.0))
        lab(px(i),y+26,format(v,'012b'),col if bad else M,6.65,'center',fontfamily='DejaVu Sans Mono')
lab((px(4)+px(5))/2,42,'3 flips',R,7.4,'center',True)
line(4,103,644,103)
lab(4,194,'Lines connect masks that differ in one bit.',M,8)
lab(px(4),194,'One failed clause',R,8,'center',True)
save('midpoint')

# Archived comparison of partitions, not counts mistaken for identical labels.
regs=data('registered')
labels=list(dict.fromkeys(r['fixture'] for r in regs))
ax=canvas(1.88)
for j,name in enumerate(labels):
    x=98+36.8*j
    lab(x,15,{'positive':'Pos','joint9':'J9','mixed':'Mix'}.get(name,name[-2:]),K,8.1,'center',True)
    for k in range(3):
        y=43+31*k
        row=next((r for r in regs if r['fixture']==name and int(r['k'])==k),None)
        val='--' if not row else ('empty' if row['vertices']=='0' else ('yes' if row['same']=='True' else 'no'))
        bg={'yes':'#D4EDE6','no':'#F8DFD2','empty':A,'--':'white'}[val]
        rect(x-17,y-14,34,28,bg)
        lab(x,y,val,{'yes':G,'no':R}.get(val,M),6.8 if val=='empty' else 8.2,'center',True)
for k in range(3): lab(7,43+k*31,f'h = {k}',K,8.8,bold=True)
lab(4,139,'Intersection only',R,8.8,bold=True)
lab(169,139,'26 disagreements in 44 comparisons. Empty levels count as matches.',K,8)
lab(4,166,'One conflict allowed',G,8.8,bold=True)
lab(169,166,'44 matches, including the same four empty levels.',K,8)
save('partitions')

tr=data('transport')
ends=data('endpoints')
ax=canvas(2.96)
lab(5,12,'n / seed / end',K,8,bold=True)
lab(122,12,'A   Freedom at the endpoint',K,8.8,bold=True)
lab(413,12,'B   Narrowest transport step',K,8.8,bold=True)
for x,c,shape,t in [(126,B,'o','Together'),(220,M,'s','One at a time'),(418,R,'|','Required'),(522,G,'o','Observed')]:
    if shape=='|': line(x,31,x,43,R,1.9)
    else: mark(x,37,c,shape)
    lab(x+10,37,t,c,7.8)
for x0,step,maxval,tick in [(125,1.26,200,50),(417,5.3,40,10)]:
    for v in range(0,maxval+1,tick):
        x=x0+step*v
        line(x,52,x,263,L,.6)
        lab(x,277,v,M,7.8,'center')
for i,e in enumerate(ends):
    y=64+26*i
    lab(5,y,f"{e['n']} / {e['seed']} / {e['end']}",K,8.3)
    if not e['moves']:
        lab(125,y,'Capped at 2,000,000 flips',R,7.8)
        lab(416,y,'No endpoint to test',M,7.8)
        continue
    x1,x2=[125+1.26*int(e[k]) for k in ('dim','moves')]
    line(x1,y,x2,y,'#96AEC2',1.35)
    mark(x1,y,B)
    mark(x2,y,M,'s')
    lab(x1-7,y,e['dim'],B,8,'right')
    lab(x2+7,y,e['moves'],M,8)
    sub=[r for r in tr if all(r[k]==e[k] for k in ('n','seed','end'))]
    s=int(sub[0]['s'])
    m=min(int(t['min_width']) for t in sub)
    x1,x2=417+5.3*s,417+5.3*m
    line(x1,y,x2,y,'#7FB7A9',1.3)
    line(x1,y-6,x1,y+6,R,1.5)
    mark(x2,y,G)
    lab(x2+7,y,m,G,8)
line(397,0,397,288,L,.9)
save('transport')

switch=data('switches')
ax=canvas(2.1)
lab(4,12,'Eight switches, 256 parallel edges',K,9,bold=True)
lab(4,34,'Orange marks a crossing of core size 16.',M,8.5)
for j,b in enumerate([0,2,4,6,8]):
    off=(1<<b)-1
    row=next(r for r in switch if int(r['d'])==8 and int(r['disabled'])==off)
    n=0
    x0=17+129*j
    for k in range(256):
        use=not (k&~off)
        n+=use
        rect(x0+(k%16)*6.06,51+k//16*6.06,5.1,5.1,R if use else '#DBE5EC')
    assert n==int(row['crossings'])
    lab(x0+48,167,f'{n} of 256',R,9.3,'center',True)
    lab(x0+48,188,f'{b} disabled',M,8.1,'center')
save('switches')

rows=data('faces')
ax=canvas(3.90)
lab(6,13,'n / seed',K,8.7,bold=True)
lab(115,13,'A   Peak failures on the walk',K,8.7,bold=True)
lab(402,13,'B   Smallest common dimension',K,8.7,bold=True)
lab(115,36,'Clauses, not percent',M,8.0)
lab(402,36,'As a percentage of n',M,8.0)
for base,unit,ticks in [(116,1.60,[0,35,70,105,140]),(403,38,[0,1,2,3,4,5])]:
    for t in ticks:
        x=base+t*unit
        line(x,50,x,353,L,.6)
        lab(x,372,t,M,8,'center')
for i,r in enumerate(rows):
    y=62+i*25.5
    if i%3==0 and i: line(4,y-12.75,644,y-12.75,L,.8)
    lab(6,y,r['n']+' / '+r['seed'],K,8.4)
    if r['status']=='unsolved':
        lab(116,y,'Unsolved',M,8.1)
        lab(403,y,'No walk',M,8.1)
        continue
    peak=int(r['peak'])
    per=int(r['min_dim'])*100/int(r['n'])
    for base,w,c,t in [(116,1.60*peak,R,peak),(403,38*per,B,'%.2f'%per)]:
        line(base,y,base+w,y,c,1.45)
        mark(base+w,y,c)
        lab(base+w+8,y,t,c,8.0)
save('walks')

rows=sorted((r for r in data('auxv') if r['distance']),key=lambda r:float(r['distance']))
ax=canvas(3.44)
lab(5,13,'n / seed',K,8.6,bold=True)
lab(94,13,'Apart',K,8.4,bold=True)
lab(161,13,'|W|',K,8.4,'center',True)
for x,c,shape,t in [(215,B,'s','Cycles + descendants'),(401,R,'D','Two true'),(522,G,'o','Scope rule')]:
    mark(x,13,c,shape,6)
    lab(x+10,13,t,c,8.1,bold=True)
for v in range(0,101,20):
    x=212+v*4.13
    line(x,39,x,291,L,.65)
    lab(x,309,str(v)+'%',M,8.1,'center')
for i,r in enumerate(rows):
    y=51+25.4*i
    if i==1: line(4,y-12.7,644,y-12.7,L,.9)
    lab(5,y,r['n']+' / '+r['seed'],K,8.2)
    lab(94,y,'%.2f'% (100*float(r['distance']))+'%',K,7.8,'center')
    lab(161,y,r['W'],K,8.1,'center')
    x1,x2,x3=[212+413*float(r[k]) for k in ['cycles','refined','scope']]
    line(x1,y,x3,y,'#95A6B1',1.3)
    mark(x1,y,B,'s',5.5)
    mark(x2,y,R,'D',5.6)
    mark(x3,y,G,'o',6)
lab(420,331,'Fraction of changed forced variables retained',M,8.1,'center')
save('cores')

sizes=data('sizes')
shells=data('shells')
ax=canvas(2.31)
lab(5,13,'A   Fewest unprotected sources',K,8.8,bold=True)
lab(348,13,'B   Change after moving on a face',K,8.8,bold=True)
for x,t,c in [(5,'Zero',B),(78,'One',R)]:
    rect(x,32,9,9,c)
    lab(x+15,36,t,c,8.1)
lab(348,36,'Source count relative to the chosen witness',M,7.9)
for h in range(3):
    counts=Counter(int(r['sources']) for r in sizes if int(r['h'])==h)
    assert set(counts)=={0,1}
    y=70+44*h
    lab(4,y,f'h = {h}',K,8.3)
    rect(48,y-9,counts[0]*.49,18,B)
    rect(48+counts[0]*.49,y-9,counts[1]*.49,18,R)
    lab(48+sum(counts.values())*.49+6,y,sum(counts.values()),K,8.3,bold=True)
    lab(48,y+20,f"{counts[0]} zero,  {counts[1]} one",M,7.9)
for j,u in enumerate([-1,0,1,2]):
    lab(431+j*58,63,f'{u:+}' if u else '0',K,8.5,'center')
    for t in [1,2,3]:
        count=sum(int(r['corners']) for r in shells if int(r['t'])==t and int(r['delta'])==u)
        y=90+35*(t-1)
        rect(405+j*58,y-15,53,30,'#D6EDE5' if u<0 else A if u==0 else '#F8E3D9')
        lab(431+j*58,y,count,G if u<0 else M if u==0 else R,9,'center',True)
        if j==0: lab(350,y,f't = {t}',K,8.5)
line(330,4,330,197,L,.85)
lab(4,212,'Unit: reference, budget, required size.',M,8)
lab(348,212,'Unit: a noncentral corner, with repetition.',M,8)
save('witnesses')

# Controlled chains: the paths and a matching separator, not independent samples.
with (root/'data/supplement/chains.csv').open() as f:
    chains=list(csv.DictReader(f))
with (root/'data/supplement/routes.csv').open() as f:
    assert [(r['s'],r['capacity']) for r in chains]==[(r['s'],r['disjoint_paths']) for r in csv.DictReader(f)]
ax=canvas(2.53)
lab(4,13,'A   One exchange inside the chain',K,8.6,bold=True)
lab(296,13,'B   Disjoint routes between the end faces',K,8.6,bold=True)
lab(6,38,'Bits shown in order: retiring, incoming.',M,7.9)
for x,y,X,Y in [(50,166,50,73),(50,73,214,73),(214,73,214,166),(214,166,50,166)]:
    line(x,y,X,Y,'#CCD6DB',1.4)
for x,y,X,Y in [(50,166,50,73),(50,73,214,73)]:
    ax.annotate('',xy=(X,Y),xytext=(x,y),arrowprops=dict(arrowstyle='-|>',shrinkA=16,shrinkB=16,color=B,lw=1.8))
for x,y,t,c in [(50,166,'00',B),(50,73,'01',B),(214,73,'11',B),(214,166,'10',R)]:
    lab(x,y,t,c,9.2,'center',True,bbox=dict(boxstyle='round,pad=.32',fc='white',ec=c,lw=1.2))
lab(50,196,'Enter',B,7.7,'center')
lab(214,196,'Stay',R,7.7,'center')
lab(237,73,'Exit',B,7.7)
lab(132,228,'Two paths share no corner.',K,8.5,'center')
line(272,2,272,237,L,.8)
for x,t,c in [(310,'s',K),(390,'Lower bound',M),(493,'Full chain',B),(598,'One entry',R)]:
    lab(x,45,t,c,8.2,'center',True)
line(293,60,643,60,L)
for i,r in enumerate(chains):
    y=76+i*23
    if i%2==0: rect(293,y-10,350,20,A)
    for x,key,c in [(310,'s',K),(390,'lower_ceiling',M),(493,'capacity',B),(598,'thin',R)]:
        lab(x,y,r[key],c,8.6,'center',c==B)
save('capacity')
