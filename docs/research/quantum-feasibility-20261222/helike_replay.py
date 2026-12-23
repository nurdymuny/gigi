"""Independently replay saved finite Helike matrices, no physics regeneration."""
import hashlib
import io
import json
import subprocess
import sys

import numpy as np
import scipy.linalg as la

from common import HERE,save

PIN="06f611709259ad157b514213f1f457ebd9911e14"
FOLDER="research/helike-quantum-probe-20261123/survey-20261124T021903Z-c326a3c5"


def blob(name):
    return subprocess.check_output(["git","show",f"{PIN}:{FOLDER}/{name}"],cwd=HERE)


def replay(case):
    data=blob(case["arrays"])
    sha=hashlib.sha256(data).hexdigest()
    assert sha==case["arrays_sha256"]
    with np.load(io.BytesIO(data),allow_pickle=False) as z:
        h,s=z["H"],z["S"]
        old_e,old_v=z["energies"],z["vectors"]
        e,v=la.eigh(h,s,driver="gvd")
        assert np.all(np.isfinite(e))
        eigen_error=float(np.max(abs(e-old_e)))
        gram_error=float(np.max(abs(v.T@s@v-np.eye(len(e)))))
        stored_gram=float(np.max(abs(old_v.T@s@old_v-np.eye(len(e)))))
        def resid(a,b): return float(la.norm(h@b-s@b*a)/max(1,la.norm(h)*la.norm(b)))
        residual=resid(e,v)
        stored_residual=resid(old_e,old_v)
        assert np.allclose(e,old_e,rtol=1e-10,atol=1e-10)
        assert max(gram_error,stored_gram,residual,stored_residual)<1e-10
        assert e[1]-e[0]>1e-8*max(1,abs(e[0]))
        stop=2
        while stop<len(e) and e[stop]-e[1]<=1e-8*max(1,abs(e[1])): stop+=1
        row=dict(file=case["arrays"],sha256=sha,dimension=len(e),
                 absolute_gap=float(e[1]-e[0]),first_multiplicity=stop-1,
                 eigen_error=eigen_error,gram_error=gram_error,stored_gram=stored_gram,
                 residual=residual,stored_residual=stored_residual)
        for name,ops in (("H0",[z["scalar"]]),("H2",z["tensor"])):
            w=np.column_stack([v.T@op@v[:,0] for op in ops]); w[0]=0
            lowest=float(np.sum(abs(w[1:stop])**2)/np.sum(abs(w)**2))
            prev=case[name]["lowest_weight"]
            assert abs(lowest-prev)<1e-8
            row[name]=dict(recomputed=lowest,archive=prev,absolute_error=abs(lowest-prev))
        assert abs(row["absolute_gap"]-case["absolute_gap"])<1e-8
        return row


if __name__=="__main__":
    assert json.loads((HERE/"baseline-receipt.json").read_text())["pass_gate"]
    raw=blob("receipt.json")
    receipt=json.loads(raw)
    out=dict(source_commit=PIN,source_receipt_sha256=hashlib.sha256(raw).hexdigest(),
             original_status=receipt["status"],cases=[])
    for g2 in (.5,1,2):
        c=next(x for x in receipt["couplings"] if x["g2"]==g2)
        case=next(x for x in c["cases"] if x["cutoff"]==12)
        row=replay(case); row["g2"]=g2; out["cases"].append(row)
        print(g2,row["H0"]["recomputed"],row["H2"]["recomputed"],flush=True)
    out["pass_gate"]=True
    save("helike-replay.json",out)
