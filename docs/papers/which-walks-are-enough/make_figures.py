"""Draw the manuscript figures from saved receipts; no spectral calculation."""
import json
from pathlib import Path
from decimal import Decimal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
DATA=HERE.parents[2]/"research/arithmetic-spectrum-20261219"
FIG=HERE/"figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family":"DejaVu Serif","font.size":9,"axes.spines.top":False,
                     "axes.spines.right":False,"axes.labelcolor":"#1f2328","text.color":"#1f2328",
                     "axes.edgecolor":"#5a5f66","xtick.color":"#5a5f66","ytick.color":"#5a5f66",
                     "pdf.fonttype":42})
BLUE="#2676b8"; TEAL="#16816d"; ORANGE="#b75226"; GRAY="#5a5f66"

def load(p):return json.loads(p.read_text())
def save(fig,name):
    fig.savefig(FIG/(name+".pdf"),bbox_inches="tight",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

def paired():
    d=DATA/"lps-arithmetic-study-20261219/receipts"
    check=load(d/"postcheck.json")
    names=["lps-5-13","H-43","L-0"]
    bounds={a["name"]:a["outward_decimal"] for a in check["validation"]}
    w={k:list(map(int,(d/(k+"-walks.txt")).read_text().split())) for k in names[1:]}
    assert w["H-43"][:8]==w["L-0"][:8]
    counts={k:load(d/(k+".json"))["counts"][0] for k in names}
    values=[float((Decimal(bounds[k][0])+Decimal(bounds[k][1]))/2) for k in names]
    colors=[GRAY,TEAL,ORANGE]
    fig,(a,b)=plt.subplots(1,2,figsize=(6.4,2.6),gridspec_kw={"width_ratios":[1,1.2]})
    fig.subplots_adjust(left=.05,right=.98,bottom=.15,top=.86,wspace=.42)
    a.axis("off");a.set_title("(a) Identical return counts",loc="left",pad=10,fontsize=10)
    a.text(.02,.93,"Word length",transform=a.transAxes,weight="bold")
    a.text(.63,.93,"H-43 = L-0",transform=a.transAxes,weight="bold",ha="center")
    for y,l in zip([.77,.63,.49,.35],[0,2,4,6]):
        a.text(.04,y,str(l),transform=a.transAxes)
        a.text(.63,y,f"{w['H-43'][l]:,}",ha="center",transform=a.transAxes)
    a.plot([0,1],[.27,.27],color="#c9cdd2",lw=.9,transform=a.transAxes)
    a.text(.02,.10,"At length 8 they differ:",transform=a.transAxes)
    a.text(.02,-.01,f"{w['H-43'][8]:,}  vs  {w['L-0'][8]:,}",transform=a.transAxes,weight="bold")
    b.set_title("(b) Maximum nontrivial magnitude",loc="left",pad=10,fontsize=10)
    y=[2,1,0]
    b.axvline(2*5**.5,color=GRAY,ls="--",lw=1)
    b.text(2*5**.5-.008,.97,r"$2\sqrt{5}$",transform=b.get_xaxis_transform(),fontsize=8,ha="right",va="top")
    for x,j,col,k in zip(values,y,colors,names):
        b.plot(x,j,marker="o",ms=6,color=col)
        left = k == "H-43"
        b.text(x-.008 if left else x+.008,j+.13,f"{x:.5f}",color=col,fontsize=8,ha="right" if left else "left")
    b.set_yticks(y,["Original","H-43","L-0"])
    b.set_xlim(4.18,4.64);b.set_ylim(-.4,2.45)
    b.set_xlabel(r"$\max|\lambda|$")
    b.grid(axis="x",color="#e1e5e8",lw=.6)
    save(fig,"paired")
    print("paired bounds",[(k,bounds[k],counts[k]) for k in names])
    print("paired return prefix",w["H-43"][:8],w["H-43"][8],w["L-0"][8])

def coverage():
    r=load(DATA/"lps-sequential-certification-20261219/receipts/OUTCOMES.json")
    d=r["deduplicated"];P=d["P"]["coverage"];W=d["W"]["coverage"]
    x=[a["budget"] for a in P];p=[a["moment_calls"] for a in P];w=[a["moment_calls"] for a in W]
    assert x==[a["budget"] for a in W] and d["n"]==96
    assert all(a["moment_errors"]==0 for a in P+W)
    fig,ax=plt.subplots(figsize=(6.4,2.9))
    ax.axhline(d["n"],color=GRAY,ls="--",lw=.9)
    ax.step(x,p,where="post",color=BLUE,label="Power + localizing",lw=1.9)
    ax.step(x,w,where="post",color=TEAL,label="With polynomial witness",lw=1.9)
    ax.plot(x,p,"o",color=BLUE,ms=4);ax.plot(x,w,"s",color=TEAL,ms=4)
    ax.annotate("96 of 96",(28,96),xytext=(33,80),color=TEAL,
                arrowprops={"arrowstyle":"-","color":TEAL,"lw":.8},fontsize=9)
    ax.annotate("56",(10,56),xytext=(10,66),color=TEAL,ha="center")
    ax.annotate("24",(10,24),xytext=(12,12),color=BLUE,ha="center")
    ax.set_xlim(3,62);ax.set_ylim(0,105)
    ax.set_xticks(x);ax.set_yticks([0,24,48,72,96])
    ax.set_xlabel("Longest word counted");ax.set_ylabel("Correct moment-only decisions")
    ax.grid(axis="y",color="#e1e5e8",lw=.6)
    ax.legend(loc="lower right",frameon=False,fontsize=9)
    fig.tight_layout()
    save(fig,"coverage")
    print("coverage",list(zip(x,p,w)),"decision totals",d["n"],d["failing"])

if __name__=="__main__":
    paired();coverage()
