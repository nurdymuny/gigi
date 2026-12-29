"""Second-order effective Hamiltonian on a degenerate lowest singlet cluster (scalable), and the 3+1-dimensional box refinement.

Extends lowest_note_d11_pert2.py: normal modes are built as (spatial mode) x (colour), the lowest spatial multiplet may be
d-fold, and the singlet cluster is spanned by psi_st = N_st sum_a a^+_{sa} a^+_{ta} |0> (s <= t in the multiplet). For
psi_i = sum C_i[x,y] a^+_x a^+_y |0>:  <psi_i|a^+_x a_y|psi_j> = 4 (C_i^* C_j)_{xy},  <psi_i|a^+_x a^+_y a_u a_v|psi_j> = 4 C_i^*[x,y] C_j[u,v].
Veff_gap[i,j] = first order (h2, h4, and the A1A1 norms as bilinear forms)
              - 18 sum rho^{ij}_{x x'} G2[x', x] - 36 sum_z v_i[z] conj(v_j[z]) / (2 w1 + wz)
              - [ 2 sum F_i^* F_j / (wk + wl - w1) + 4 sum F_i^*[k,y,l] F_j[k,l,y] / wk ],
with G2[x',x] = sum_{yz} T3^*[x',y,z] T3[x,y,z] / (w1 + wy + wz), v_i[z] = sum C_i^*[k,l] T3[k,l,z], F_j[k,l,y] = 2 sum_m T21[k,l;m] C_j[m,y].
The eigenvalues are the second-order gap shifts of the cluster; kappa (explicit time, z -> 0) = -trace / (dim * w1).
3+1 dimensions (Kogut-Susskind, every link 1, every face 2): at fixed size the bare coupling z is dimensionless, so the
physical gap is G L = n G0(n) + g0^2 n Delta(n) + O(g0^4); the second-order physical coefficient is n Delta(n).
Usage: python3 -I lowest_note_d11_pert3.py check | cubefock | box N
"""
import sys, math, itertools, time
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import lowest_note_d11_pert as P
import lowest_note_d11_pert2 as P2
import lowest_note_d11_refine as RF

class EngineD(P2.Engine):
    def __init__(self, M):
        self._init_w(M)                                            # face expansion: self.M, self.nq, self.qs, self.Wc
        m = M["m"]; nq = 3 * m
        K = np.zeros((nq, nq))
        for a, terms in M["edges"]:
            for mu in range(3):
                v = np.zeros(nq)
                for (x, side, s) in terms: v[3 * x + mu] += s
                K += (a / 4) * np.outer(v, v)
        V = self.V_full
        Ks, Vs = K[0::3, 0::3], V[0::3, 0::3]
        assert np.allclose(K, np.kron(Ks, np.eye(3))) and np.allclose(V, np.kron(Vs, np.eye(3))), "not colour-diagonal"
        ek, Uk = np.linalg.eigh(Ks); Kh = Uk @ np.diag(ek ** 0.5) @ Uk.T; Kmh = Uk @ np.diag(ek ** -0.5) @ Uk.T
        lam, O = np.linalg.eigh(Kh @ Vs @ Kh); ws = 2 * np.sqrt(lam); o = np.argsort(ws); ws, O = ws[o], O[:, o]
        Sq, Sp = Kh @ O, Kmh @ O
        self.om = np.repeat(ws, 3); N = len(self.om); self.N = N
        self.qa = np.zeros((nq, N)); self.pa = np.zeros((nq, N))
        for x in range(m):
            for mu in range(3):
                self.qa[3 * x + mu, mu::3] = Sq[x] / np.sqrt(ws)
                self.pa[3 * x + mu, mu::3] = 0.5 * Sp[x] * np.sqrt(ws)
        self.d = int(np.sum(np.abs(ws - ws[0]) < 1e-9 * max(1.0, ws[0])))
        self.low = list(range(3 * self.d)); self.w1 = ws[0]; self.ws = ws
        pairs = [(s, t) for s in range(self.d) for t in range(s, self.d)]
        self.Cs = []
        for (s, t) in pairs:
            C = np.zeros((3 * self.d, 3 * self.d))
            for a in range(3):
                if s == t: C[3 * s + a, 3 * s + a] = 1 / math.sqrt(6)
                else: C[3 * s + a, 3 * t + a] = C[3 * t + a, 3 * s + a] = 1 / (2 * math.sqrt(3))
            self.Cs.append(C)
        self.pairs = pairs

    def _init_w(self, M):
        """Face expansion through order z^4, once per word shape (signs of the chords), then relabelled to each face."""
        import sympy
        self.M = M; m = M["m"]; nq = 3 * m; self.nq = nq
        z = sympy.Symbol("z"); cache = {}
        self.Wterms = [[], [], []]                                  # order z^k of W/z^2: list of (coef, [q indices])
        for b, word in M["faces"]:
            shape = tuple(sgn for (_, sgn) in word)
            if shape not in cache:
                g = sympy.symbols(f"g0:{3 * len(shape)}")
                Q = (sympy.Integer(1), sympy.Matrix([0, 0, 0]))
                for slot, sgn in enumerate(shape):
                    qv = sympy.Matrix(g[3 * slot:3 * slot + 3]); r2 = (qv.T * qv)[0]
                    s0 = 1 - z ** 2 * r2 / 2 + z ** 4 * r2 ** 2 / 24; vv = (z - z ** 3 * r2 / 6) * qv * sgn
                    s1, v1 = Q
                    trunc = lambda e: sympy.Add(*[t for t in sympy.Add.make_args(sympy.expand(e)) if sympy.degree(t, z) <= 4])
                    Q = (trunc(s1 * s0 - (v1.T * vv)[0]), (s1 * vv + s0 * v1 - v1.cross(vv)).applyfunc(trunc))
                Wf = sympy.expand((1 - Q[0]) / z ** 2)
                cache[shape] = [[(float(c), [i for i, e in enumerate(mon) for _ in range(e)])
                                 for mon, c in sympy.Poly(sympy.expand(Wf.coeff(z, k)), *g).terms()] if Wf.coeff(z, k) != 0 else []
                                for k in range(3)]
            slots = [x for (x, _) in word]
            for k in range(3):
                for (c, gi) in cache[shape][k]:
                    self.Wterms[k].append((b * c, [3 * slots[i // 3] + i % 3 for i in gi]))
        self.Wc = [None, None, None]                                # the parent's term generator then yields edge terms only

    def terms(self):
        yield from P2.Engine.terms(self)
        for k, key in ((1, "H1"), (2, "H2")):
            for (c, idx) in self.Wterms[k]:
                yield (key, c, [self.q(i) for i in idx])

    @property
    def V_full(self):
        nq = self.nq; V = np.zeros((nq, nq))
        for (c, idx) in self.Wterms[0]:
            i, j = idx; V[i, j] += c / 2; V[j, i] += c / 2
        return V

    def run_cluster(self):
        N, low, L = self.N, self.low, len(self.low)
        T3low = np.zeros((L, N, N), complex); T21low = np.zeros((L, N, N), complex)
        lin_a = np.zeros(N, complex); lin_b = np.zeros(N, complex); h2 = np.zeros((L, L), complex); h4 = np.zeros((L, L, L, L), complex)
        nc = len(self.Cs); A1mat = np.zeros((nc, nc), complex)
        lowix = np.array(low)
        CHUNK = 4000; bufU, bufV, bufW3, bufW21 = [], [], [], []
        def flush():
            if not bufU: return
            U = np.array(bufU).T; Vv = np.array(bufV).T; W3b = np.array(bufW3); W21b = np.array(bufW21)
            for x in range(L):
                T3low[x] += (U * W3b[:, x][None, :]) @ Vv.T
                T21low[x] += (U * W21b[:, x][None, :]) @ Vv.T
            bufU.clear(); bufV.clear(); bufW3.clear(); bufW21.clear()
        for kind, c, Ls in self.terms():
            if kind == "H1":
                al = [l[0] for l in Ls]; be = [l[1] for l in Ls]
                for i in range(3):
                    j, k = [t for t in range(3) if t != i]
                    for (u, v) in ((be[j], be[k]), (be[k], be[j])):        # rank-one pieces, summed later by matmul
                        bufU.append(u); bufV.append(v)
                        bufW3.append((c / 6) * be[i][lowix]); bufW21.append((c / 2) * al[i][lowix])
                if len(bufU) >= CHUNK: flush()
                for (i, j, k) in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
                    cc = self.con(Ls[i], Ls[j]); lin_a += c * cc * al[k]; lin_b += c * cc * be[k]
            elif kind == "H2":
                r = len(Ls); al = [l[0][lowix] for l in Ls]; be = [l[1][lowix] for l in Ls]
                if r == 2:
                    h2 += c * (np.outer(be[0], al[1]) + np.outer(be[1], al[0]))
                else:
                    for S in itertools.combinations(range(4), 2):
                        T = [t for t in range(4) if t not in S]
                        h4 += c * np.einsum("x,y,u,v->xyuv", be[S[0]], be[S[1]], al[T[0]], al[T[1]])
                    for (i, j) in itertools.combinations(range(4), 2):
                        k, l = [t for t in range(4) if t not in (i, j)]
                        h2 += c * self.con(Ls[i], Ls[j]) * (np.outer(be[k], al[l]) + np.outer(be[l], al[k]))
            else:
                A1mat += c * self.a1a1_cluster(Ls)
        flush()
        om, w1 = self.om, self.w1
        W3 = 1.0 / (w1 + om[:, None] + om[None, :])
        G2 = np.einsum("pyz,qyz->pq", np.conj(T3low), T3low * W3[None])        # G2[x', x] = sum conj(T3[x']) T3[x] W
        Veff = np.zeros((nc, nc), complex)
        for i, Ci in enumerate(self.Cs):
            for j, Cj in enumerate(self.Cs):
                rho = 4 * np.conj(Ci) @ Cj                                      # rho^{ij}_{xy}
                first = np.sum(h2 * rho) + 4 * np.einsum("xyuv,xy,uv->", h4, np.conj(Ci), Cj)
                c2 = 18 * np.sum(rho * G2.T)                                    # sum_{x x'} rho[x,x'] G2[x',x]
                vi = np.einsum("kl,klz->z", np.conj(Ci), T3low[:, lowix, :])
                vj = np.einsum("kl,klz->z", np.conj(Cj), T3low[:, lowix, :])
                c1 = 36 * np.sum(vi * np.conj(vj) / (2 * w1 + om))
                Fi = 2 * np.einsum("mkl,my->kly", T21low, Ci); Fj = 2 * np.einsum("mkl,my->kly", T21low, Cj)
                Wf = 1.0 / (om[:, None] + om[None, :] - w1)
                fd = 2 * np.sum(np.conj(Fi) * Fj * Wf[:, :, None])
                fe = 4 * np.einsum("kyl,kly,k->", np.conj(Fi[:, lowix, :]), Fj[:, lowix, :], 1.0 / om)
                Veff[i, j] = first + A1mat[i, j] - c2 - c1 - fd - fe
        self.herm_err = np.abs(Veff - Veff.conj().T).max(); self.lin_err = max(np.abs(lin_a).max(), np.abs(lin_b).max())
        Veff = (Veff + Veff.conj().T) / 2
        return np.linalg.eigvalsh(Veff), Veff

    def a1a1_cluster(self, A1):
        N, low = self.N, np.array(self.low)
        X = np.zeros((N, N), complex); Y = np.zeros((N, N), complex); Z = np.zeros((N, N), complex); C = 0j
        for (c, l1, l2) in A1:
            (a1_, b1), (a2_, b2) = l1, l2
            X += c * np.outer(b1, b2); Y += c * (np.outer(b1, a2_) + np.outer(b2, a1_)); Z += c * np.outer(a1_, a2_)
            C += c * self.con(l1, l2)
        Xs = (X + X.T) / 2; Zs = (Z + Z.T) / 2
        nc = len(self.Cs); out = np.zeros((nc, nc), complex)
        XL = Xs[:, low]; XLL = Xs[np.ix_(low, low)]; YL = Y[:, low]; ZLL = Zs[np.ix_(low, low)]
        for i, Ci in enumerate(self.Cs):
            for j, Cj in enumerate(self.Cs):
                rho = 4 * np.conj(Ci) @ Cj
                n4 = 4 * np.einsum("kp,kq,qp->", np.conj(XL), XL, rho) + 4 * np.sum(np.conj(Ci) * XLL) * np.sum(Cj * np.conj(XLL))
                Gi = 2 * YL @ Ci; Gj = 2 * YL @ Cj
                Gi[low, :] += C * Ci; Gj[low, :] += C * Cj
                n2 = np.sum(np.conj(Gi) * Gj) + np.sum(np.conj(Gi[low, :]) * Gj[low, :].T)
                n0 = 4 * np.conj(np.sum(ZLL * Ci)) * np.sum(ZLL * Cj)
                out[i, j] = n4 + n2 + n0
        return out

def box(n, m=None, l=None):
    m = n if m is None else m; l = n if l is None else l
    V = [(i, j, k) for i in range(n + 1) for j in range(m + 1) for k in range(l + 1)]
    links = [((i, j, k), (i + 1, j, k)) for i in range(n) for j in range(m + 1) for k in range(l + 1)] + \
            [((i, j, k), (i, j + 1, k)) for i in range(n + 1) for j in range(m) for k in range(l + 1)] + \
            [((i, j, k), (i, j, k + 1)) for i in range(n + 1) for j in range(m + 1) for k in range(l)]
    faces = [[(i, j, k), (i + 1, j, k), (i + 1, j + 1, k), (i, j + 1, k)] for i in range(n) for j in range(m) for k in range(l + 1)] + \
            [[(i, j, k), (i, j + 1, k), (i, j + 1, k + 1), (i, j, k + 1)] for i in range(n + 1) for j in range(m) for k in range(l)] + \
            [[(i, j, k), (i, j, k + 1), (i + 1, j, k + 1), (i + 1, j, k)] for i in range(n) for j in range(m + 1) for k in range(l)]
    return V, links, faces

def check():
    refs = {"sphere": [-0.708333, -0.4375, -0.4375], "tetrahedron": sorted([-55 / 48] + [-37 / 48] * 3 + [-19 / 48] * 2),
            "tetrahedron_path": sorted([-55 / 48] + [-37 / 48] * 3 + [-19 / 48] * 2), "disk": [-0.613987], "plaquette": [-0.3125]}
    for name, ref in refs.items():
        E = EngineD(P.MODELS[name]); ev, _ = E.run_cluster()
        print(f"{name:17s}: multiplet d={E.d}, cluster {len(ev)}; new engine {np.round(np.sort(ev), 6).tolist()} vs Fock {np.round(sorted(ref), 6).tolist()}"
              f"  (Hermiticity {E.herm_err:.1e}, linear terms {E.lin_err:.1e})", flush=True)
    V, links, faces = box(1)
    M = RF.chord_model(V, links, faces, RF.bfs_tree(V, links, (0, 0, 0)), (0, 0, 0))
    E = EngineD(M); ev, _ = E.run_cluster()
    print(f"cube 1x1x1        : chords {M['m']}, spatial frequencies {np.round(E.ws, 6).tolist()}, d={E.d}; cluster shifts {np.round(np.sort(ev), 6).tolist()}"
          "  (Fock cross-check: mode cubefock)", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "check": check()
    elif sys.argv[1] == "box":
        n = int(sys.argv[2]); V, links, faces = box(n)
        M = RF.chord_model(V, links, faces, RF.bfs_tree(V, links, (0, 0, 0)), (0, 0, 0))
        t0 = time.time(); E = EngineD(M); ev, _ = E.run_cluster()
        print(f"n={n}: chords {M['m']}, modes {E.N}, lowest spatial frequency {E.w1:.6f} (d={E.d}), free singlet gap {2 * E.w1:.6f}, "
              f"cluster shifts {np.round(np.sort(ev), 6).tolist()}, mean {np.mean(ev):+.6f}; n*mean {n * np.mean(ev):+.6f}; {time.time() - t0:.1f}s", flush=True)

def cube_fock():
    """Independent check of the 1x1x1 cube (faces with up to four chords) against the Fock engine."""
    V, links, faces = box(1)
    M = RF.chord_model(V, links, faces, RF.bfs_tree(V, links, (0, 0, 0)), (0, 0, 0))
    E = EngineD(M); ev, _ = E.run_cluster()
    print(f"cube 1x1x1, new engine : {np.round(np.sort(ev), 6).tolist()}", flush=True)
    P.MODELS["cube1"] = M
    B = P.build("cube1", 5); om = np.round(B["om"], 10); g0, _ = P.second_order(B, 0.0)      # Nmax 5 is exact for a two-quanta level
    w1 = sorted(set(om.tolist()))[0]; evf, _ = P.second_order(B, round(2 * w1, 9))
    print(f"cube 1x1x1, Fock engine (Nmax 5, dim {len(B['basis'])}): {np.round(np.sort(evf - g0[0]), 6).tolist()}", flush=True)

if __name__ == "__main__" and sys.argv[1] == "cubefock": cube_fock()

def fitbox(logfile):
    """Physical second-order coefficient n * mean(Delta) of the box refinements, increments and two asymptotic forms."""
    import re
    rows = []
    for line in open(logfile):
        m = re.match(r"n=(\d+): .*free singlet gap ([\d.]+), cluster shifts \[([^\]]*)\], mean ([+-][\d.]+)", line)
        if m:
            sh = [float(v) for v in m.group(3).split(",")]
            rows.append((int(m.group(1)), float(m.group(2)), float(m.group(4)), min(sh)))
    n = np.array([r[0] for r in rows]); G0 = np.array([r[1] for r in rows]); D = n * np.array([r[2] for r in rows])
    Dmin = n * np.array([r[3] for r in rows])
    print(" n  n*G0    n*mean(Delta)  increment   ratio    n*min(Delta)  relative n*mean/(n*G0)")
    for i in range(len(n)):
        inc = D[i] - D[i - 1] if i else None
        rat = (D[i] - D[i - 1]) / (D[i - 1] - D[i - 2]) if i >= 2 else None
        print(f"{n[i]:2d} {n[i] * G0[i]:6.3f}   {D[i]:+.6f}     " + (f"{inc:+.6f}" if inc is not None else "         ") +
              "   " + (f"{rat:.3f}" if rat is not None else "     ") + f"    {Dmin[i]:+.6f}     {D[i] / (n[i] * G0[i]):+.6f}")
    sel = n >= 2
    for lab, Y in (("cluster mean", D), ("most compressed singlet", Dmin)):
        A = np.vstack([np.ones(sel.sum()), 1 / n[sel], 1 / n[sel] ** 2]).T; c = np.linalg.lstsq(A, Y[sel], rcond=None)[0]
        res = np.abs(A @ c - Y[sel]).max()
        print(f"{lab}: form D_inf + a/n + b/n^2 on n >= 2: D_inf = {c[0]:+.4f}, a = {c[1]:+.4f}, b = {c[2]:+.4f}, max residual {res:.1e}")
        B = np.vstack([np.ones(sel.sum()), n[sel] ** -0.5]).T; c2, *_ = np.linalg.lstsq(B, Y[sel], rcond=None)
        print(f"{lab}: form D_inf + a/sqrt(n) on n >= 2: D_inf = {c2[0]:+.4f}, a = {c2[1]:+.4f}, max residual {np.abs(B @ c2 - Y[sel]).max():.1e}")
        if sel.sum() >= 4:                                       # out-of-sample test: fit on the first three, predict the last
            k = np.where(sel)[0]; f3 = k[:3]; last = k[-1]
            A3 = np.vstack([np.ones(3), 1 / n[f3], 1 / n[f3] ** 2]).T; c3 = np.linalg.solve(A3, Y[f3])
            B3 = np.vstack([np.ones(3), n[f3] ** -0.5]).T; c4, *_ = np.linalg.lstsq(B3, Y[f3], rcond=None)
            print(f"{lab}: fitted on n = {int(n[f3[0]])}-{int(n[f3[-1]])}, the 1/n form predicts n = {int(n[last])} at "
                  f"{c3[0] + c3[1] / n[last] + c3[2] / n[last] ** 2:+.5f}, the 1/sqrt(n) form at {c4[0] + c4[1] / math.sqrt(n[last]):+.5f}; actual {Y[last]:+.5f}")
        for m_ in (1, 2, 3):
            a_, b_ = 2 ** m_, 2 ** (m_ + 1)
            print(f"      fitted dyadic shell {a_} -> {b_}: {c[1] * (1 / b_ - 1 / a_) + c[2] * (1 / b_ ** 2 - 1 / a_ ** 2):+.4f}")
    for a, b in ((1, 2), (2, 4)):
        if a in n and b in n: print(f"shell {a} -> {b}: {D[list(n).index(b)] - D[list(n).index(a)]:+.6f}")

if __name__ == "__main__" and sys.argv[1] == "fitbox": fitbox(sys.argv[2])
