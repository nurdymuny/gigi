"""Scalable second-order gap shift of a non-degenerate lowest singlet (two quanta of the lowest spatial mode, colour-locked).

Same Hamiltonian expansion as lowest_note_d11_pert.py (exact SU(2) vector fields, Weyl-symmetrized electric term, faces by
quaternions), but no Fock matrices: H1 and H2 are lists of products of linear forms l = sum_k (alpha_k a_k + beta_k a_k^+),
normal-ordered by Wick's theorem, and only the pieces that touch the low mode are accumulated.
  psi = (1/sqrt 6) sum_a (a^+_{1a})^2 |0>,  <psi|a^+_x a_y|psi> = (2/3) d_xy,  <psi|a^+_x a^+_y a_u a_v|psi> = (2/3) d_xy d_uv  (low x, y, u, v)
  gap shift = (2/3)(s2 + s4) + sum_{e,mu} (a_e/4)(|A1 psi|^2 - |A1 0|^2)
              - [ 12 sum_{x low, y, z} |T3[x,y,z]|^2 / (w1 + wy + wz) + 6 sum_z |sum_a T3[1a,1a,z]|^2 / (2 w1 + wz) ]
              - [ 2 sum |F[k,l,a]|^2 / (wk + wl - w1) + 4 sum F*[k,1a,b] F[k,1b,a] / wk ],   F = (2/sqrt 6) T21[k,l; 1a]
with T3 the symmetrized a^+a^+a^+ tensor and T21 the a^+a^+a tensor of the cubic part H1 (only slices with a low leg are
formed), s2, s4 the low-mode a^+a and a^+a^+aa coefficients of H2, and A1A1 (the only term with many factors) done by norms.
Validated in `check` against the Fock engine on every model it can do.
Usage: python3 -I lowest_note_d11_pert2.py check | extra | grid N
"""
import sys, math, itertools, time
import numpy as np
import sympy
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import lowest_note_d11_pert as P
import lowest_note_d11_refine as RF

EPS = np.zeros((3, 3, 3))
for (i, j, k) in itertools.permutations(range(3)): EPS[i, j, k] = np.linalg.det(np.eye(3)[[i, j, k]])

class Engine:
    def __init__(self, M):
        self.M = M; m = M["m"]; nq = 3 * m; self.nq = nq
        K = np.zeros((nq, nq))
        for a, terms in M["edges"]:
            for mu in range(3):
                v = np.zeros(nq)
                for (x, side, s) in terms: v[3 * x + mu] += s
                K += (a / 4) * np.outer(v, v)
        self.qs = sympy.symbols(f"q0:{nq}"); z = sympy.Symbol("z"); qs = self.qs
        Wpoly = 0
        for b, word in M["faces"]:
            Q = (sympy.Integer(1), sympy.Matrix([0, 0, 0]))
            for (x, sgn) in word:
                qv = sympy.Matrix(qs[3 * x:3 * x + 3]); r2 = (qv.T * qv)[0]
                s0 = 1 - z ** 2 * r2 / 2 + z ** 4 * r2 ** 2 / 24; vv = (z - z ** 3 * r2 / 6) * qv * sgn
                s1, v1 = Q
                Q = (sympy.expand(s1 * s0 - (v1.T * vv)[0]), (s1 * vv + s0 * v1 - v1.cross(vv)).applyfunc(sympy.expand))
            Wpoly += b * (1 - Q[0])
        Wpoly = sympy.expand(Wpoly / z ** 2)
        self.Wc = [sympy.Poly(sympy.expand(Wpoly.coeff(z, k)), *qs) if Wpoly.coeff(z, k) != 0 else None for k in range(3)]
        V = np.zeros((nq, nq))
        for mon, coef in self.Wc[0].terms():
            idx = [i for i, e in enumerate(mon) for _ in range(e)]
            i, j = idx; V[i, j] += float(coef) / 2; V[j, i] += float(coef) / 2
        ek, Uk = np.linalg.eigh(K); Kh = Uk @ np.diag(ek ** 0.5) @ Uk.T; Kmh = Uk @ np.diag(ek ** -0.5) @ Uk.T
        lam, O = np.linalg.eigh(Kh @ V @ Kh); om = 2 * np.sqrt(lam); order = np.argsort(om); om, O = om[order], O[:, order]
        self.om = om; N = len(om); self.N = N
        Sq, Sp = Kh @ O, Kmh @ O
        self.qa = Sq / np.sqrt(om)[None, :]                       # q_i = sum_k qa[i,k] (a_k + a_k^+)
        self.pa = 0.5 * Sp * np.sqrt(om)[None, :]                 # p_i = sum_k i pa[i,k] (a_k^+ - a_k)
        assert abs(om[2] - om[0]) < 1e-9 and (len(om) == 3 or om[3] - om[0] > 1e-6), f"lowest mode not a non-degenerate colour triplet: {om[:6]}"
        self.low = [0, 1, 2]; self.w1 = om[0]

    def q(self, i): return (self.qa[i].astype(complex), self.qa[i].astype(complex))
    def p(self, i): return (-1j * self.pa[i], 1j * self.pa[i])
    @staticmethod
    def comb(forms):
        a = sum(c * f[0] for c, f in forms); b = sum(c * f[1] for c, f in forms); return (a, b)
    @staticmethod
    def con(l1, l2): return np.dot(l1[0], l2[1])                 # <0| l1 l2 |0>

    # ---------------- term lists
    def terms(self):
        """Yield ('H1'|'H2', coef, [linear forms]) for all terms except the A1 A1 products, and ('A1', a_e, bilinear list)."""
        for a, terms in self.M["edges"]:
            for mu in range(3):
                A0 = self.comb([(s, self.p(3 * x + mu)) for (x, side, s) in terms])
                A1 = []                                            # list of (coef, l1, l2)
                A2 = []                                            # list of (coef, l1, l2, l3)
                for (x, side, s) in terms:
                    sg = 1 if side == "L" else -1
                    for i in range(3):
                        for j in range(3):
                            if EPS[i, j, mu] != 0: A1.append((s * sg * EPS[i, j, mu], self.q(3 * x + j), self.p(3 * x + i)))
                        # {X2, p_i} with X2 = (1/6)(q_mu q_i - delta |q|^2), X2 p + p X2
                        mons = [(1 / 6, 3 * x + mu, 3 * x + i)] + ([(-1 / 6, 3 * x + k, 3 * x + k) for k in range(3)] if i == mu else [])
                        for (cf, u, v) in mons:
                            A2.append((s * cf, self.q(u), self.q(v), self.p(3 * x + i)))
                            A2.append((s * cf, self.p(3 * x + i), self.q(u), self.q(v)))
                for (c, l1, l2) in A1:
                    yield ("H1", a / 4 * c, [A0, l1, l2]); yield ("H1", a / 4 * c, [l1, l2, A0])
                for (c, l1, l2, l3) in A2:
                    yield ("H2", a / 4 * c, [A0, l1, l2, l3]); yield ("H2", a / 4 * c, [l1, l2, l3, A0])
                yield ("A1", a / 4, A1)
        for k, key in ((1, "H1"), (2, "H2")):
            if self.Wc[k] is None: continue
            for mon, coef in self.Wc[k].terms():
                idx = [i for i, e in enumerate(mon) for _ in range(e)]
                yield (key, float(coef), [self.q(i) for i in idx])

    # ---------------- accumulation
    def run(self):
        N, low = self.N, self.low
        T3low = np.zeros((3, N, N), complex); T21low = np.zeros((3, N, N), complex)
        lin_a = np.zeros(N, complex); lin_b = np.zeros(N, complex); v12 = np.zeros(N, complex)
        s2 = 0j; s4 = 0j; a1 = 0.0
        for kind, c, Ls in self.terms():
            if kind == "H1":
                (a1_, b1), (a2_, b2), (a3_, b3) = Ls; al = [a1_, a2_, a3_]; be = [b1, b2, b3]
                for x in range(3):
                    acc = np.zeros((N, N), complex)
                    for i in range(3):
                        j, k = [t for t in range(3) if t != i]
                        acc += be[i][low[x]] * (np.outer(be[j], be[k]) + np.outer(be[k], be[j]))
                    T3low[x] += (c / 6) * acc
                    acc = np.zeros((N, N), complex)
                    for i in range(3):
                        j, k = [t for t in range(3) if t != i]
                        acc += al[i][low[x]] * (np.outer(be[j], be[k]) + np.outer(be[k], be[j]))
                    T21low[x] += (c / 2) * acc
                for (i, j, k) in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
                    cc = self.con(Ls[i], Ls[j]); lin_a += c * cc * al[k]; lin_b += c * cc * be[k]
                for i in range(3):
                    j, k = [t for t in range(3) if t != i]
                    v12 += c * be[i] * sum(al[j][low[x]] * al[k][low[x]] for x in range(3)) * 2
            elif kind == "H2":
                r = len(Ls); al = [l[0] for l in Ls]; be = [l[1] for l in Ls]
                if r == 2:
                    s2 += c * sum(be[0][low[x]] * al[1][low[x]] + be[1][low[x]] * al[0][low[x]] for x in range(3))
                else:
                    for S in itertools.combinations(range(4), 2):
                        T = [t for t in range(4) if t not in S]
                        s4 += c * sum(be[S[0]][low[x]] * be[S[1]][low[x]] for x in range(3)) * \
                                  sum(al[T[0]][low[x]] * al[T[1]][low[x]] for x in range(3))
                    for (i, j) in itertools.combinations(range(4), 2):
                        k, l = [t for t in range(4) if t not in (i, j)]
                        s2 += c * self.con(Ls[i], Ls[j]) * sum(be[k][low[x]] * al[l][low[x]] + be[l][low[x]] * al[k][low[x]] for x in range(3))
            else:                                                  # A1 A1 by norms
                a1 += c * self.a1a1(Ls)
        om = self.om; w1 = self.w1
        first = (2 / 3) * (s2 + s4) + a1
        W3 = 1.0 / (w1 + om[:, None] + om[None, :])
        c2 = 12 * sum(np.sum(np.abs(T3low[x]) ** 2 * W3) for x in range(3))
        u = sum(T3low[x][low[x], :] for x in range(3))
        c1 = 6 * np.sum(np.abs(u) ** 2 / (2 * w1 + om))
        F = (2 / math.sqrt(6)) * T21low
        Wf = 1.0 / (om[:, None] + om[None, :] - w1)
        f_direct = 2 * sum(np.sum(np.abs(F[a]) ** 2 * Wf) for a in range(3))
        f_ex = 4 * sum(np.sum(np.conj(F[b][:, low[a]]) * F[a][:, low[b]] / om) for a in range(3) for b in range(3))
        gap = first - c2 - c1 - f_direct - f_ex
        checks = dict(linear=max(np.abs(lin_a).max(), np.abs(lin_b).max()), one_quantum=np.abs(v12).max(), imag=abs(np.imag(gap)))
        return float(np.real(gap)), checks

    def a1a1(self, A1):
        """|A1 psi|^2 - |A1 0|^2 for the quadratic operator A1 = sum c l1 l2."""
        N, low = self.N, self.low
        X = np.zeros((N, N), complex); Y = np.zeros((N, N), complex); Z = np.zeros((N, N), complex); C = 0j
        for (c, l1, l2) in A1:
            (a1_, b1), (a2_, b2) = l1, l2
            X += c * np.outer(b1, b2); Y += c * (np.outer(b1, a2_) + np.outer(b2, a1_)); Z += c * np.outer(a1_, a2_)
            C += c * self.con(l1, l2)
        Xs = (X + X.T) / 2; Zs = (Z + Z.T) / 2
        vac = abs(C) ** 2 + 2 * np.sum(np.abs(Xs) ** 2)
        # psi pieces: 4-quanta (X), 2-quanta (Y and C), 0-quanta (Z)
        n4 = 2 * np.sum(np.abs(Xs) ** 2) + 4 * (2 / 3) * sum(np.sum(np.abs(Xs[low[x], :]) ** 2) for x in range(3)) \
             + (2 / 3) * abs(sum(Xs[low[x], low[x]] for x in range(3))) ** 2
        G = np.zeros((N, 3), complex)
        for a in range(3):
            G[:, a] = (2 / math.sqrt(6)) * Y[:, low[a]]
            G[low[a], a] += C / math.sqrt(6)
        n2 = np.sum(np.abs(G) ** 2) + sum(np.conj(G[low[a], b]) * G[low[b], a] for a in range(3) for b in range(3))
        n0 = (4 / 6) * abs(sum(Zs[low[a], low[a]] for a in range(3))) ** 2
        return float(np.real(n4 + n2 + n0 - vac))

def check():
    rows = [("plaquette", P.MODELS["plaquette"], -0.3125), ("disk", P.MODELS["disk"], -0.613987)]
    for n, ref in ((1, -1.25), (2, -0.260911)):
        V, links, faces = RF.grid(n)
        rows.append((f"grid {n}x{n} (comb tree)", RF.chord_model(V, links, faces, RF.comb_tree(n), (0, 0)), ref))
        rows.append((f"grid {n}x{n} (bfs tree, far corner)", RF.chord_model(V, links, faces, RF.bfs_tree(V, links, (n, n)), (n, n)), ref))
    for name, M, ref in rows:
        E = Engine(M); t0 = time.time(); g, ch = E.run()
        print(f"{name:34s}: new engine {g:+.6f} vs Fock engine {ref:+.6f} (diff {g - ref:+.1e}); "
              f"checks {ch['linear']:.1e}/{ch['one_quantum']:.1e}/{ch['imag']:.1e}; {time.time() - t0:.1f}s", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "check": check()
    elif sys.argv[1] == "grid":
        n = int(sys.argv[2]); V, links, faces = RF.grid(n)
        E = Engine(RF.chord_model(V, links, faces, RF.comb_tree(n), (0, 0)))
        t0 = time.time(); g, ch = E.run()
        print(f"n={n}: modes {E.N}, lowest free frequency {E.w1:.6f}, lowest singlet gap {2 * E.w1:.6f}, second-order shift {g:+.6f}; "
              f"checks {ch['linear']:.1e}/{ch['one_quantum']:.1e}/{ch['imag']:.1e}; {time.time() - t0:.1f}s")

def checks_extra():
    """The cubic-vertex validation (unequal-weight tetrahedron) and spanning-tree independence of the refined grids."""
    base = P.MODELS["tetrahedron"]
    Mt = dict(m=3, edges=[(w, t) for w, (_, t) in zip([1.0, 1.3, 0.8, 1.1, 0.9, 1.2], base["edges"])],
              faces=[(w, wd) for w, (_, wd) in zip([0.5, 0.65, 0.4, 0.55], base["faces"])])
    P.MODELS["tet_unequal"] = Mt
    B = P.build("tet_unequal", 7); om = np.round(B["om"], 10)
    g0, i0 = P.second_order(B, 0.0, split=True); w1 = sorted(set(om.tolist()))[0]
    ev, info = P.second_order(B, round(2 * w1, 9), split=True)
    g, ch = Engine(Mt).run()
    print(f"tetrahedron, unequal weights (cubic vertex present): Fock engine {ev[0] - g0[0]:+.8f} "
          f"(of which the gauge-dependent cubic part {info['cubic'][0] - i0['cubic'][0]:+.6f}); new engine {g:+.8f}")
    for n in (3, 4):
        V, links, faces = RF.grid(n)
        for label, (tr, root) in {"comb": (RF.comb_tree(n), (0, 0)), "bfs, far corner": (RF.bfs_tree(V, links, (n, n)), (n, n)),
                                  "bfs, centre": (RF.bfs_tree(V, links, (n // 2, n // 2)), (n // 2, n // 2))}.items():
            g, ch = Engine(RF.chord_model(V, links, faces, tr, root)).run()
            print(f"grid n={n}, tree {label:16s}: second-order shift {g:+.10f}")

if __name__ == "__main__" and sys.argv[1] == "extra": checks_extra()
