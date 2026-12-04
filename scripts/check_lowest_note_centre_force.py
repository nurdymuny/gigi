"""Differentiate the Berger centre spectrum in two neutral directions in small axial blocks."""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import runpy
import unittest

import numpy as np
from scipy import sparse as sp
from scipy.integrate import trapezoid
from scipy.special import digamma

from check_lowest_note_equilibrium import (
    PLANE, S, T, T3, SOURCES, archived_stencils, block_data, cluster, eigen_derivative,
    neutral_tree, parallel_derivative, require, to_neutral, write_evidence,
)
from helike_m3_zeta import gamma_m_half
from lowest_note_kinetic_block import neutral_direction


PREVIOUS = "eab2991a680f61c21e7790ebeba3c3ac5dc25be61858c52ce0462a4d61299902"
WINDOWS = ((.003, .02), (.004, .03))


def cluster_trace(mu, slopes):
    order = np.argsort(mu)
    mu, slopes = mu[order], slopes[order]
    boundaries = np.flatnonzero(np.diff(mu) > 3e-11*np.maximum(1, abs(mu[1:])))+1
    starts = np.r_[0, boundaries]
    widths = np.diff(np.r_[starts,len(mu)])
    return np.add.reduceat(mu, starts)/widths, np.add.reduceat(slopes, starts, axis=0)


def heat_force(eps, mu, slopes):
    omega = np.sqrt(mu)
    x = eps[:,None]
    return (.5*np.exp(-x*mu)*(.5/omega-x*omega))@slopes


def design(eps, order):
    x = eps/eps[-1]
    log = np.log(x)
    return np.column_stack([np.ones_like(x), log] +
                           [c for k in range(1,order+1) for c in (x**k,x**k*log)])


def fit_log(eps, values, order):
    basis = design(eps, order)
    coef = np.linalg.lstsq(basis, values, rcond=None)[0]
    A = coef[0]-math.log(eps[-1])*coef[1]
    return A, coef[1], A-np.euler_gamma*coef[1], float(np.max(abs(basis@coef-values)))


def axial_basis(f):
    weights, U = np.linalg.eigh(1j*f["EPS"][:,0,:])
    require(np.allclose(weights, [-1,0,1], atol=1e-14,rtol=0), "bad axial basis")
    rotations = [U.conj().T@f["EPS"][:,k,:]@U for k in range(3)]
    return U, rotations


def spin_frame(j):
    weights = j-2*np.arange(j+1)
    m = weights/2
    spin_raise = sp.diags(np.sqrt((j/2-m[1:])*(j/2+m[1:]+1)), 1, shape=(j+1,j+1))
    spin = (sp.diags(m), (spin_raise+spin_raise.T)/2, (spin_raise-spin_raise.T)/(2j))
    return weights, [-2j*K/sc for K,sc in zip(spin,(math.sqrt(T),1,1))]


def product(A, B, C):
    return sp.kron(sp.kron(A,B,format="csr"),C,format="csr")


def charge_leak(operator, qout, qin):
    a = operator.tocoo()
    return float(np.max(abs(a.data[qout[a.row]!=qin[a.col]]), initial=0))


def make_axial(f, j, M, directions, axial):
    U, rotations = axial
    mr, frame = spin_frame(j)
    d, Id, I3 = j+1, sp.eye(j+1,format="csr"), sp.eye(3,format="csr")
    c = np.array([2*math.sqrt(T),2/math.sqrt(T),2/math.sqrt(T)])
    E = f["EPS"]
    form_colour = np.kron(U,U)
    W = np.arange(-2,3,2)
    qg = (W[:,None]+mr).ravel()
    qv = (W[:,None]+qg).ravel()

    def perturbations(A):
        curl = sum(A[k,k]*product(rotations[k],rotations[k],Id) for k in range(3))
        gauge = sum(A[k,k]*product(U.conj().T[:,k:k+1],rotations[k],Id) for k in range(3))
        return curl, gauge

    def curvature(B):
        mag = np.einsum("ic,ijk,abc->jakb",B,E,E).reshape(9,9)
        return sp.kron(form_colour.conj().T@mag@form_colour,Id,format="csr")

    L, G = perturbations(M)
    L += product(-U.conj().T@np.diag(c)@U,I3,Id)
    for k in range(3):
        L += product(rotations[k],I3,frame[k])
        G += product(U.conj().T[:,k:k+1],I3,frame[k])
    Bmat = f["magnetic"](M,T)[0]
    R = curvature(Bmat)
    derivs = []
    for u in directions:
        nL, nG = perturbations(u)
        # Analytic derivative of -c_i M_i + cof(M)_i; no displaced eigensolves.
        dB = -c[:,None]*u + np.einsum("ijk,abc,ja,kb->ic", E,E,u,M)
        derivs.append((nL,nG,curvature(dB)))
    leakage = max([charge_leak(L,qv,qv),charge_leak(G,qv,qg),charge_leak(R,qv,qv)] +
                  [max(charge_leak(l,qv,qv),charge_leak(g,qv,qg),charge_leak(r,qv,qv)) for l,g,r in derivs])
    require(leakage < 1e-10, f"non-axial matrix elements at j={j}: {leakage}")
    return qv,qg,L,G,R,derivs,leakage


def sector(f, j, M, directions, axial):
    qv,qg,L,G,R,derivs,leak = make_axial(f,j,M,directions,axial)
    values, slopes, largest = [], [], 0
    for q in np.unique(qv):
        i, k = np.flatnonzero(qv==q), np.flatnonzero(qg==q)
        largest = max(largest, len(i))
        l, g = L[i,:][:,i].toarray(), G[i,:][:,k].toarray()
        U, sigma, _ = np.linalg.svd(g,full_matrices=True)
        rank = int(np.count_nonzero(sigma > 1e-9*max(1, np.max(sigma,initial=0))))
        require(rank == len(k), f"scalar rank loss at j={j}, charge2={q}")
        N = U[:,rank:]
        H = l.conj().T@l+R[i,:][:,i].toarray()
        mu,V = np.linalg.eigh(N.conj().T@H@N)
        V = N@V
        derivatives = []
        for nL,nG,nR in derivs:
            dl,dg = nL[i,:][:,i].toarray(),nG[i,:][:,k].toarray()
            dh = dl.conj().T@l+l.conj().T@dl+nR[i,:][:,i].toarray()
            derivatives.append(np.diag(parallel_derivative(V,g,dg,H,dh)).real)
        values.extend(mu)
        slopes.extend(np.column_stack(derivatives))
    require(largest <= 9 and len(values) == 6*(j+1), f"axial slice dimension j={j}")
    return np.asarray(values),np.asarray(slopes),leak


def chunked_force(eps, mu, slopes):
    out = np.zeros((len(eps),slopes.shape[1]))
    for i in range(0,len(mu),4096):
        out += heat_force(eps,mu[i:i+4096],slopes[i:i+4096])
    return out


def heat_derivative(eps, mu, slopes):
    out = np.zeros((len(eps),slopes.shape[1]))
    for i in range(0,len(mu),4096):
        out -= eps[:,None]*(np.exp(-eps[:,None]*mu[i:i+4096])@slopes[i:i+4096])
    return out


def matched_zeta(window, fast_mu, fast_d, slow_mu, slow_d):
    tau0 = window[1]
    eps = np.geomspace(*window,48)
    powers = np.arange(7)/2
    X = eps[:,None]**powers
    c = np.linalg.lstsq(X,heat_derivative(eps,fast_mu,fast_d)
                          +heat_derivative(eps,slow_mu,slow_d),rcond=None)[0]
    regular = np.zeros(2)
    for p, a in zip(powers,c):
        regular += a*(math.log(tau0) if p == .5 else tau0**(p-.5)/(p-.5))
    y = -tau0*slow_mu
    term = np.ones_like(y)
    slow_lower_derivative = term/.5
    for n in range(1,60):
        term = term*y/n
        slow_lower_derivative += term/(.5+n)
    regular += math.sqrt(tau0)*(slow_lower_derivative@slow_d)
    tau = np.geomspace(*window,400)
    remainder = (heat_derivative(tau,fast_mu,fast_d)+heat_derivative(tau,slow_mu,slow_d)
                 -(tau[:,None]**powers)@c)
    regular += trapezoid(tau[:,None]**-1.5*remainder,tau,axis=0)
    tail_derivative = gamma_m_half(tau0*fast_mu)/(2*np.sqrt(fast_mu)) \
                    -np.exp(-tau0*fast_mu)/(math.sqrt(tau0)*fast_mu)
    regular += tail_derivative@fast_d
    return ((regular-c[1]*digamma(-.5))/(2*math.gamma(-.5)), c[1]/(4*math.sqrt(math.pi)))


def check_dense(f, M, j, dirs, mu, slopes):
    ref = block_data(f,M,j)
    dense = np.column_stack([eigen_derivative(f,ref,M,j,u) for u in dirs])
    a,da = cluster_trace(mu,slopes)
    b,db = cluster_trace(ref[0],dense)
    require(a.shape == b.shape and np.allclose(a,b,atol=1e-9,rtol=1e-12), f"dense clusters j={j}")
    require(np.allclose(da,db,atol=2e-8,rtol=0), f"dense trace derivative j={j}")
    return float(np.max(abs(da-db),initial=0))


def detuning_slopes(f,m,dirs,C):
    _,_,_,dmu = cluster(f,m)
    _, hess = neutral_tree(m,T,S)
    slow = np.array([C@((neutral_tree(m+n,T,S)[1]-neutral_tree(m-n,T,S)[1])/2)@C for n in dirs])
    pair = 4*np.asarray(dirs)@dmu
    return {"pair_squared":pair.tolist(),"slow_squared":slow.tolist(),
            "detuning":(pair-slow).tolist(),"tree_slow_squared":np.linalg.eigvalsh(hess).tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builder",type=Path)
    parser.add_argument("spectra",type=Path)
    parser.add_argument("previous",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    require(not args.out.exists(), "refuse to overwrite evidence")
    suite = unittest.defaultTestLoader.loadTestsFromName("test_lowest_note_centre_force")
    tests = unittest.TextTestRunner().run(suite)
    require(tests.wasSuccessful() and tests.testsRun == 3, "centre force method tests failed")
    for p, h in ((args.builder,SOURCES["fast_blocks.py"]), (args.spectra/T3,SOURCES[T3]), (args.previous,PREVIOUS)):
        require(hashlib.sha256(p.read_bytes()).hexdigest() == h, f"unregistered {p.name}")
    old = json.loads(args.previous.read_text(encoding="utf-8"))
    f = runpy.run_path(str(args.builder))
    with gzip.open(args.spectra/T3,"rt",encoding="utf-8") as stream:
        points = json.load(stream)["results"]["points"]
    M = np.array(points[0]["field"])
    Ca = archived_stencils(points,M)["C",.05][0]
    U,_ = neutral_direction(Ca,f["EPS"][:,0,:])
    C = to_neutral(U)
    P = np.array([-C[1],C[0]])
    dirs_m = [C,P]
    dirs = [U,np.einsum("i,ijk->jk",P,PLANE)]
    axial = axial_basis(f)
    data, max_spectrum, max_dense, max_leak, raw_force = [], 0.,0.,0.,0.
    for j in range(201):
        mu, slopes, leak = sector(f,j,M,dirs,axial)
        target = np.asarray(points[0]["sectors"][j]["slice"])
        require(target.shape == mu.shape, f"archive slice dimension j={j}")
        max_spectrum = max(max_spectrum,float(np.max(abs(np.sort(mu)-target)/np.maximum(1,abs(target)))))
        max_leak = max(max_leak,leak)
        require(max_spectrum<1e-10,f"archive eigenvalue mismatch j={j}")
        if j:
            require(np.min(mu)>0,f"nonpositive fast mode j={j}")
        if 1<=j<=8:
            max_dense = max(max_dense,check_dense(f,M,j,dirs,mu,slopes))
        if 1<=j<=12:
            raw_force += (j+1)*float(np.sum(slopes[:,0]/np.sqrt(mu)))/4
        a,b = cluster_trace(mu,slopes)
        data.append((a,(j+1)*b))
        if j and j%50 == 0:
            print(f"checked centre sectors through j={j}",flush=True)
    oracle = old["force_oracle"]["parallel"]
    require(abs(raw_force-oracle)<1e-6,"registered breathing derivative was not reproduced")
    W = f["magnetic"](M,T)[0]
    c = np.array([2*math.sqrt(T),2/math.sqrt(T),2/math.sqrt(T)])
    log_expected = (22/3)/(16*math.pi**2)*2*math.pi**2*math.sqrt(T)*np.array([
        np.sum(W*(-c[:,None]*u+np.einsum("ijk,abc,ja,kb->ic",f["EPS"],f["EPS"],u,M)))
        for u in dirs
    ])
    low, high = sorted(row["richardson"] for row in old["finite_projection"]["windows"])
    slow_mu,slow_d = data[0]
    results = []
    for cutoff in (180,200):
        mu,d = (np.concatenate(x) for x in zip(*data[1:cutoff+1]))
        for window in WINDOWS:
            eps = np.geomspace(*window,72)
            values = chunked_force(eps,mu,d)
            matched, matched_B = matched_zeta(window,mu,d,slow_mu,slow_d)
            fits = []
            for order in (3,4):
                A,B,z,res = fit_log(eps,values,order)
                pass_breathing = bool(low <= z[0] <= high)
                pass_log = abs(B-log_expected) <= np.maximum(1e-6,2e-3*abs(log_expected))
                fits.append(dict(order=order,A=A.tolist(),B=B.tolist(),finite=z.tolist(),max_residual=res,
                                 force_gate=pass_breathing,log_gates=pass_log.tolist()))
            results.append(dict(jmax=cutoff,window=window,fits=fits,matched_zeta=matched.tolist(),
                                matched_B=matched_B.tolist(),eps=eps.tolist(),raw=values.tolist()))
    passed = all(r["force_gate"] and all(r["log_gates"]) for row in results if row["jmax"]==200 for r in row["fits"])
    evidence = dict(status="PASS_CENTRE_GATES" if passed else "HOLD_EQUILIBRIUM",
                    scope="centre derivative only; matched-zeta alternative not used to retune gates",
                    archive_breathing_range=[low,high], predicted_B=log_expected.tolist(),
                    maximum_scaled_archive_error=max_spectrum, maximum_dense_derivative_error=max_dense,
                    maximum_offcharge_entry=max_leak, raw_breathing_j12=raw_force,
                    m0=to_neutral(M).tolist(), neutral_directions=[n.tolist() for n in dirs_m],
                    detuning_slopes=detuning_slopes(f,to_neutral(M),dirs_m,C), results=results)
    write_evidence(args.out,evidence)
    print(json.dumps({**{k:v for k,v in evidence.items() if k!="results"},
                      "results":[{k:v for k,v in r.items() if k not in ("raw","eps")} for r in results]},indent=2))


if __name__ == "__main__":
    main()
