"""The three frozen published reference gates; no novel-panel inputs."""
import math
import platform
import sys

import numpy as np
import scipy
import scipy.linalg as la
from scipy.optimize import minimize

from common import BOND, X, Y, Z, I, basis, bond_gate, gevp, h_bit, h_kron, kqd, save, step


def h2():
    h = -1.04886087 * I - 0.7967368 * Z + 0.18121804 * X
    reference = float(la.eigvalsh(h)[0])
    total = reference + 0.71997

    def expectation(t):
        state = np.array([np.cos(t[0]/2), np.sin(t[0]/2)])
        return float(np.vdot(state, h @ state).real)

    def gradient(t):
        return np.array([(expectation(t + math.pi/2) - expectation(t - math.pi/2))/2])

    results = []
    for initial in (0,1,2):
        res = minimize(expectation, np.array([float(initial)]), jac=gradient, method="BFGS",
                       options={"gtol": 1e-10})
        results.append(dict(initial=initial, energy=float(res.fun), angle=float(res.x[0]),
                            evaluations=res.nfev, converged=bool(res.success)))
    ok = max(abs(reference+1.8659468547627318), abs(total+1.1459768547627318),
             *(abs(x["energy"]-reference) for x in results)) < 1e-8
    return dict(electronic=reference,total=total,vqe=results,pass_gate=ok)


def ring():
    edges = [(0,1,1),(1,2,1),(2,3,1),(0,3,1)]
    h = h_bit(4,edges,list(range(16)))/4
    other = h_kron(4,edges)/4
    values = la.eigvalsh(h)
    expected = np.array([-2]+[-1]*3+[0]*7+[1]*5)
    err = float(max(np.max(np.abs(h-other)),np.max(np.abs(values-expected))))
    return dict(spectrum=values.tolist(),max_error=err,pass_gate=err<1e-10)


def chain():
    n = 12
    edges = [(i,i+1,1) for i in [*range(0,n-1,2),*range(1,n-1,2)]]
    states = np.array([1<<i for i in range(n)])
    v0 = basis(n,64)
    h = h_bit(n,edges,states.tolist())
    e,v = la.eigh(h)
    ref = v0[states]
    ref_energy = float(np.vdot(ref,h@ref).real)
    weight = float(abs(np.vdot(ref,v[:,0]))**2)
    dt = math.pi/33
    evolved=[]
    srow=[]
    hrow=[]
    for d in range(10):
        vd = step(v0,edges,d*dt,5)
        sub = vd[states]
        assert abs(la.norm(sub)-1)<1e-12
        evolved.append(sub)
        # One branch is the reference, the other is the evolved state.
        # The X/Y ancilla observables yield the real/imaginary cross terms.
        pair = np.concatenate([ref,sub])/np.sqrt(2)
        srow.append(complex(np.vdot(pair,np.kron(X,np.eye(n))@pair).real,
                            np.vdot(pair,np.kron(Y,np.eye(n))@pair).real))
        hrow.append(complex(np.vdot(pair,np.kron(X,h)@pair).real,
                            np.vdot(pair,np.kron(Y,h)@pair).real))
        assert abs(srow[-1]-np.vdot(ref,sub))<1e-12
        assert abs(hrow[-1]-np.vdot(ref,h@sub))<1e-12
    S=la.toeplitz(np.conj(srow),srow)
    H=la.toeplitz(np.conj(hrow),hrow)
    vals=[gevp(H[:r,:r],S[:r,:r],1e-12) for r in range(1,11)]
    est=[row[0] for row in vals]
    ranks=[row[2] for row in vals]
    target_s=np.array([1, .758-.596j,.203-.836j,-.291-.636j,-.444-.229j,-.276+.053j,-.044+.051j,.006-.121j,-.155-.218j,-.345-.101j])
    target_h=np.array([7,4.842-4.76j,.044-6.185j,-3.791-3.653j,-4.137+.39j,-1.495+2.654j,1.331+1.777j,1.85-.763j,-.032-2.278j,-2.222-1.372j])
    targets=[7,4.184510657551266,3.5539074630394136,3.3366270761341044,3.252017453225087,
             3.2300275138879186,3.2299154099085685,3.2298063744216776,3.2296778282872456,3.223647515867734]
    rowerr=float(max(np.max(abs(np.array(srow)-target_s)),np.max(abs(np.array(hrow)-target_h))))
    earlyerr=float(max(abs(np.array(est[:5])-np.array(targets[:5]))))
    test_state=np.array([1,2j,3,-2j],dtype=complex)/np.sqrt(18)
    gate_err=float(la.norm(bond_gate(test_state,0,1,.37)-la.expm(-.37j*BOND)@test_state))
    exact_analytic=7-4*math.cos(math.pi/12)
    exact_cols=la.expm(-0j*h)@np.column_stack([v @ (np.exp(-1j*d*dt*e)*(v.conj().T@ref)) for d in range(10)])
    direct=kqd(np.column_stack(evolved),h,tuple(range(1,11)))
    exact_direct=kqd(exact_cols,h,tuple(range(1,11)))
    ok=(abs(ref_energy-7)<1e-10 and abs(e[0]-3.136296694843727)<1e-10
        and abs(e[0]-exact_analytic)<1e-10 and abs(weight-.163827)<1e-6
        and rowerr<.002 and earlyerr<2e-4 and gate_err<1e-12)
    def pairs(row): return [[z.real,z.imag] for z in row]
    return dict(reference_energy=ref_energy,exact_floor=float(e[0]),analytic_floor=exact_analytic,
                reference_weight=weight,dt=dt,gate_error=gate_err,
                first_row_error=rowerr,early_estimate_error=earlyerr,
                s_first_row=pairs(srow),h_first_row=pairs(hrow),
                toeplitz_energies=est,printed_energies=targets,retained_ranks=ranks,
                toeplitz_gram_eigenvalues=la.eigvalsh(S).tolist(),
                direct_gram=direct,exact_time_gram=exact_direct,pass_gate=ok)


if __name__ == "__main__":
    report=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
                platform=platform.system(),h2=h2(),ring=ring(),ibm_chain=chain())
    report["pass_gate"]=all(report[k]["pass_gate"] for k in ("h2","ring","ibm_chain"))
    save("baseline-receipt.json",report)
    print({k:report[k]["pass_gate"] for k in ("h2","ring","ibm_chain")})
    print("IBM row error",report["ibm_chain"]["first_row_error"],"early energy error",report["ibm_chain"]["early_estimate_error"])
    sys.exit(0 if report["pass_gate"] else 1)
