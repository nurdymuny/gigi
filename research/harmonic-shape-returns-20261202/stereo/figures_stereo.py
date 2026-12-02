"""Render the two camera views, timing evidence and diagnostic lifted path."""
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from paired import ROOT, TOL, decode, segment, slerp

BLUE, GREEN, GOLD = '#24507a', '#187563', '#a75029'
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
                     'axes.titleweight':'normal','savefig.facecolor':'white'})


def overlay(ax, image, plane, label=None, name=None):
    ax.imshow(image, cmap='gray',vmin=0,vmax=220)
    mask=segment(image,100)
    if mask is not None:
        ax.contour(mask,levels=[.5],linewidths=.65,colors=['#a6e5cf'])
        row,col=np.nonzero(mask); center=np.array([col.mean(),row.mean()])
        direction=np.array([plane[0],-plane[1]])
        if np.linalg.norm(direction)>.08:
            ax.annotate('',center+34*direction,center,arrowprops={'arrowstyle':'-|>','color':'#ffc068','lw':1.9})
    ax.set_axis_off()
    if label: ax.set_title(label, fontsize=9.5, loc='left')
    if name: ax.text(-.08,.5,name,transform=ax.transAxes,ha='right',va='center',fontsize=9)


def main():
    rows=json.loads((ROOT/'stereo-results.json').read_text())
    r=rows[0]; case=r['diagnostic']; windows=case['intervals']; crossing=case['projected_return_frames']; a,b,c=crossing
    audit=r['sync']['blocks']; observations=np.load(ROOT/'pair-1-observations.npz')
    top=observations['above'][1,:,0]/(1-.56**2); side=observations['side'][1,:,0]/(1-.56**2)

    fig,ax=plt.subplots(1,2,figsize=(12,4.5),layout='constrained',gridspec_kw={'width_ratios':[1.6,1]})
    fig.suptitle('Camera timing: strong at zero lag, but the full pair misses the gate',x=.012,ha='left',fontsize=18)
    ax[0].plot(top,label='Above camera',color=BLUE,lw=1.6); ax[0].plot(side,label='Side camera',color=GREEN,lw=1.15)
    ax[0].axvspan(a,c,color=BLUE,alpha=.10,label='First two projected returns'); ax[0].set_xlim(0,114)
    ax[0].set(xlabel='Exported frame number',ylabel='Shared squared flow-axis component',ylim=(-.03,1.16))
    ax[0].legend(loc='upper center',frameon=False,fontsize=8,ncols=3)
    ax[1].bar(np.arange(4),[z['margin'] for z in audit],color=[BLUE,BLUE,BLUE,GOLD])
    ax[1].axhline(.015,color=GOLD,ls='--',label='Required margin 0.015'); ax[1].legend(frameon=False,fontsize=8)
    ax[1].set(xticks=np.arange(4),xticklabels=['Full clip','First third','Middle third','Last third'],
              ylabel='Zero-lag advantage over runner-up'); ax[1].tick_params(axis='x',labelsize=8)
    fig.savefig(ROOT/'stereo-clock.png',dpi=170); plt.close(fig)

    d=windows[2]['display']; assert d['status']=='diagnostic only'
    frames=np.array(d['frames']); path=np.array(d['axis']); raw_res=np.array(d['residuals'])
    def at(f):
        i=int(np.floor(f))-frames[0]; j=min(i+1,len(path)-1)
        return slerp(path[i],path[j],f-np.floor(f))
    ends=np.stack([at(x) for x in crossing]); ray=np.round(crossing).astype(int)
    _,topcam=decode(1,'above',True); _,sidecam=decode(1,'side',True)

    fig=plt.figure(figsize=(12.8,8.8),layout='constrained')
    fig.suptitle('Following the axis through two projected returns',ha='left',x=.038,fontsize=22)
    grid=fig.add_gridspec(5,5,height_ratios=[1,1,2.4,.68,.13])
    picked=[ray[0],round((a+b)/2),ray[1],round((b+c)/2),ray[2]]
    tags=['Start','Mid-turn','Return 1','Mid-turn','Return 2']
    for j,(k,tag) in enumerate(zip(picked,tags)):
        n=path[k-frames[0]]
        overlay(fig.add_subplot(grid[0,j]),topcam[k],n[[0,1]],f'{tag} / frame {k}','Above' if j==0 else None)
        overlay(fig.add_subplot(grid[1,j]),sidecam[k],n[[0,2]],name='Side' if j==0 else None)
    mesh=fig.add_subplot(grid[2:4,:2],projection='3d')
    az,elev=np.meshgrid(np.linspace(0,2*np.pi,34),np.linspace(0,np.pi,15))
    mesh.plot_wireframe(np.cos(az)*np.sin(elev),np.sin(az)*np.sin(elev),np.cos(elev),color='.79',linewidth=.45,alpha=.55)
    for i,(start,end,color) in enumerate(((a,b,BLUE),(b,c,GREEN))):
        j=np.arange(np.ceil(start),np.floor(end)+1,dtype=int); line=np.vstack((ends[i],path[j-frames[0]],ends[i+1]))
        mesh.plot(*line.T,color=color,lw=2.35)
    for k,(p,color) in enumerate(zip(ends,[GOLD,BLUE,GREEN])):
        mesh.scatter(*p,color=color,s=33,depthshade=False); mesh.text(*(1.12*p),str(k+1),color=color,fontsize=9)
    mesh.set(xlabel='Flow',ylabel='Gradient',zlabel='Vorticity',xlim=(-1.12,1.12),ylim=(-1.12,1.12),zlim=(-1.12,1.12)); mesh.set_box_aspect((1,1,1))
    mesh.set_title('One diagnostic lift on the unit sphere',loc='left',fontsize=12)
    mesh.view_init(elev=31,azim=-56)
    for axis in [mesh.xaxis,mesh.yaxis,mesh.zaxis]: axis.set_ticks([-.75,0,.75])
    ax=fig.add_subplot(grid[2,2:]); residual=fig.add_subplot(grid[3,2:],sharex=ax)
    for j,(label,color) in enumerate(zip(['Flow','Gradient','Vorticity'],[BLUE,GREEN,GOLD])):
        ax.plot(frames,path[:,j],lw=1.8,label=label,color=color)
    for i,x in enumerate(crossing):
        ax.axvline(x,ls=':',color='.60'); residual.axvline(x,ls=':',color='.60')
        ax.text(x,1.05,str(i+1),ha='center',color='#262626',fontsize=9)
    ax.set(ylabel='Lifted unit-axis components',ylim=(-1.13,1.17)); ax.set_title('The full sequence, in recorded frame order',loc='left',fontsize=12); ax.legend(frameon=False,fontsize=8,loc='lower left',ncols=3)
    ax.tick_params(labelbottom=False); ax.grid(axis='y',color='.91')
    residual.plot(frames,raw_res,color=GOLD,lw=1.15)
    residual.fill_between(frames,TOL,raw_res,where=raw_res>TOL,color=GOLD,alpha=.22)
    residual.axhline(TOL,ls='--',color=GOLD,label='Fit limit 0.10'); residual.legend(frameon=False,fontsize=8,loc='upper right')
    residual.set(xlabel='Exported frame number',ylabel='Fit residual'); residual.set_xlim(frames[0]-1,frames[-1]+1)
    note=fig.add_subplot(grid[4,:]); note.set_axis_off()
    note.text(0,.34,'DIAGNOSTIC ONLY. Both camera views are recorded; gold arrows are a model fit, not observed markers. Synchronization/fit acceptance did not clear.',fontsize=9.1,color=GOLD)
    fig.savefig(ROOT/'stereo-turn.png',dpi=160); plt.close(fig)


if __name__=='__main__':
    main()
