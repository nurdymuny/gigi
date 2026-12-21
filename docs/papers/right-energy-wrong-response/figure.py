"""Plot archived values only; no spectral computation."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parent
case=json.loads((root/"numeric.json").read_text())["t=9,x=-3/2,y=1/2,j=2"]
rows=case["weights"][1:]
a=np.array([int(w["alpha"]) for w in rows])
e=np.array([100*w["direct_excess"] for w in rows])
plt.rcParams.update({"font.family":"serif","font.size":10,"axes.spines.top":False,
                     "axes.spines.right":False,"axes.labelcolor":"#24282d",
                     "xtick.color":"#24282d","ytick.color":"#24282d"})
fig, (left,right)=plt.subplots(1,2,figsize=(8.1,3.4),layout="constrained")
for ax in (left,right):
    ax.set_xscale("log",base=4)
    ax.set_xticks(a, [str(x) for x in a])
    ax.set_xlabel(r"Penalty weight $\alpha$")
    ax.grid(axis="y",alpha=.18)
left.plot(a,[case["twist"]]*len(a),"o-",color="#2879b9")
left.set_ylim(case["twist"]-.5,case["twist"]+.5)
left.set_yticks([case["twist"]],["−83/9"])
left.set_ylabel("Lowest eigenvalue")
left.set_title("(a) The exact floor")
right.plot(a,e,"o-",color="#c65324")
right.set_yscale("log")
right.set_ylim(.65,270)
right.axhline(1,color="#357e63",linestyle="--",label="1% tolerance")
right.set_ylabel("Worst horizontal work excess (%)")
right.set_title("(b) The response to a load")
right.annotate("153.06%",(1,e[0]),xytext=(7,0),textcoords="offset points")
right.legend(loc="upper right",frameon=False)
fig.savefig(root/"floor-response.pdf",bbox_inches="tight")
fig.savefig(root/"floor-response.png",dpi=160,bbox_inches="tight")
