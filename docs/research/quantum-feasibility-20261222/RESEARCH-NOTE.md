# Which Quantum Measurements Are Enough?

## From spectral exclusion to adaptive quantum work

Bee Rosa Davis | Davis Geometric | December 22, 2026

**Status:** research note and feasibility review, not a submitted competition entry. The original registered run is complete. Sections 1--5 explain and analyze that run; Section 6 is descriptive arithmetic on its pre-existing receipts; Section 7 gives a new mathematical observation derived from the declared Hamiltonian, and Sections 8--10 propose unrun methods and tests. No additional eigenspectrum, quantum evolution, or paid computation was run for this note.

## Abstract

I tested whether exact symmetry-resolved counting moments can prevent unnecessary quantum eigensolver calls on small spin Hamiltonians. Three independent reference calculations and a finite-matrix replay of Helike preceded a fixed panel of 24 Hamiltonians, giving 48 spin-flip parity blocks. I used an exact signed double cover to carry the integer Hamiltonian moments into GIGI's existing graph-walk primitive. Gershgorin and power-sum screening excluded no block; the full Christoffel atom-removal test excluded two with independently proved strict positivity of the shifted Hamiltonian. The proposed reduction was 4.17%, below the registered 25% requirement. Independent positive-definiteness tests show that these two were also the only blocks that could be strictly excluded under the original variational incumbent. It is therefore not a shortage of walk moments that limited this test. I identify a second obstruction: for the declared two-local Hamiltonian on an even number of spins, the two global spin-flip parity moment prefixes must agree until the order reaches half the number of spins. At that first possible distinguishing order their difference is a signed weighted perfect-matching sum, an identity checked against all 24 existing records. The next direction is to use partial, independently bounded variational estimates to improve the incumbent before spending the remainder of the quantum budget, and to obtain symmetry moments without enumerating the entire state space. A retrospective diagnostic of the saved Krylov estimates indicates that this is worth investigating, but is not a new certificate or a demonstration of quantum advantage.

## 1. Why I took this approach

When two calculations compete for the lowest energy, I want to know whether both calculations actually need to be finished. An eigenvalue estimate in one calculation may be very good; a separate argument can establish that another set of states has no energy low enough to compete. Those are different kinds of information. The first concerns a state we have reached. The second concerns all states in a specified space.

This distinction connects two earlier pieces of my work:

- [Which Walks Are Enough?](https://doi.org/10.5281/zenodo.25430518) uses exact mixed word moments in irreducible sectors of finite arithmetic graphs. The held-out graph experiment resolved every one of its 96 nontrivial block observations at the specified budget. Its argument concerns an unnormalized counting measure, where any spectral atom has mass at least one.
- [Helike as a Probe of a Quantum Yang-Mills Model](https://github.com/nurdymuny/gigi/tree/06f611709259ad157b514213f1f457ebd9911e14/docs/papers/helike-quantum-probe) investigates which parts of an independently computed finite spectrum are reached by geometry-derived scalar and tensor observables. In the original N=12 finite basis at the strongest coupling, 99.153995% of the excited tensor response lies in the first excited level. The original cutoff survey remains unresolved as a scientific convergence result.

I did not use a Helike eigenvalue as an energy in the new spin system. I carried across the question that Helike raised: how much does a geometric choice of starting state change the part of the spectrum that can be seen? I paired that question with the separate all-spectrum certificate from my graph study. The distinction is important. A state that does not couple to a low mode cannot prove that the mode does not exist.

The NSF Quantum+X energy track motivates the longer-term application: electronic or magnetic structure calculations in materials. Phase 1 asks for quantitative, practically relevant improvement relative to strong classical methods, including a credible quantum implementation and overhead accounting ([NSF criteria](https://www.nsf.gov/funding/initiatives/grand-research-challenges/quantum-x/phases)). A small simulation is a test of an idea, not satisfaction of those requirements.

### 1.1 The record

The protocol was committed and pushed before any new computation at [`2d647a62375c63ccdb48e74c038fc7aa052828a0`](https://github.com/nurdymuny/gigi/commit/2d647a62375c63ccdb48e74c038fc7aa052828a0). The immutable [registration](REGISTRATION.md) names the source pins, panel generator, comparators, numerical budgets, acceptance rule and two-day local-only limit. There was one panel draw, no rejected cases, no change of threshold and no second feasibility run. This note is being archived on the same branch after that experiment and subsequent author review instruction.

## 2. The experimental Hamiltonian and two symmetry sectors

For even n=6 or 8, take the cycle together with all next-nearest edges, with each unordered edge counted exactly once. On each edge the signed integer coupling is drawn from {-3,-2,-1,1,2,3} in the registered order. Twelve instances at each size use a single fixed random stream. The Hamiltonian in Pauli normalization is

$$H=\sum_{\{i,j\}} J_{ij}(X_iX_j+Y_iY_j+Z_iZ_j).\tag{1}$$

The local exchange has the identity $X_iX_j+Y_iY_j+Z_iZ_j=2\operatorname{SWAP}_{ij}-I$. Its singlet energy is -3 and its triplet energy is +1 before multiplying by J. For J positive this favors the singlet; for J negative the triplet. The factor of four relative to the spin-operator convention $\mathbf S_i\cdot\mathbf S_j$ is intentional.

Equation (1) preserves the number of set bits. I fix the weight n/2 subspace $\mathcal H_m$, with dimension $D=\binom{n}{n/2}$. The global flip $F=X^{\otimes n}$ commutes with H and preserves this particular subspace. It interchanges every bit string b with its complement $\bar b$. Consequently

$$P_\pm=(I\pm F)/2,\qquad |b;\pm\rangle=(|b\rangle\pm|\bar b\rangle)/\sqrt2.\tag{2}$$

Choosing one representative b per complement pair gives two exact blocks of dimensions 10 (n=6) or 35 (n=8). They are global flip parity blocks, not total-spin irreducibles. If B and C are representative and complement index sets in matching order, the integer block is $H_\pm=H_{B,B}\pm H_{B,C}$. This identity follows from (2) and $FH=HF$. No rounded eigenbasis or approximate symmetry classification was used.

In this test the desired floor is $e_*=\min(e_+,e_-)$, where $e_s=\lambda_{\min}(H_s)$. It is the floor in the declared half-magnetization space. I do not infer the physical ground state of any particular material, nor replace the declared space by a different electron-number or spin sector.

### 2.1 The initial energy bound

Three inexpensive seed families were fixed before looking at the outcomes: a parity cat selected by minimum diagonal Rayleigh energy (CAT), a product of fixed local pairs (FIXED), and a product from the maximum-absolute-weight perfect pairing (MATCH). Pair signs follow the local exchange convention and the weakest absolute bond's sign is adjusted when needed to satisfy the parity. All three reduce to integer coordinates $w$ in the parity basis. Their exact quotient is

$$u_s(w)=\frac{w^TH_sw}{w^Tw},\qquad U=\min_{s,w} u_s(w).\tag{3}$$

The Rayleigh principle gives $e_*\le U$. Choosing a state by (3) does not establish that it couples appreciably to the ground space; even a perfect eigenstate can belong to the wrong level. The small-panel CAT and pairing searches are enumerations, not cost-free or asserted scalable state preparation. MATCH is conventional weighted pairing. An implementation given the same pairing produces exactly the same seed.

## 3. The certificate and the actual GIGI work

Define the common integer scale $M=3\sum |J_{ij}|$. By the local operator norms and triangle inequality, $\|H_s\|\le M$. The shifted matrix $A_s=MI-H_s$ is positive semidefinite. Its eigenvalues $y_i$ lie in [0,2M], and the question for a competing block is

$$e_s>U\quad\Longleftrightarrow\quad\lambda_{\max}(A_s)<T,\qquad T=M-U.\tag{4}$$

This is strict: equality does not permit eliminating a candidate minimizer. For nonpositive T the moment test refuses. The available data are $m_j=\operatorname{tr}(A_s^j)=\sum_i y_i^j$, with $m_0=d_s$. I need information from every eigenvalue, including ones absent from a chosen trial vector.

### 3.1 Signed walks as an exact computation

GIGI's archived `WeightedWalkGraph` accepts nonnegative integer edge multiplicities. A Hamiltonian contains signed entries. Rather than taking their absolute values, introduce entrywise $A^+=\max(A,0)$ and $A^-=\max(-A,0)$, and form the signed double cover

$$ B=\begin{pmatrix}A^+&A^-\\ A^-&A^+\end{pmatrix},\qquad P=\begin{pmatrix}I\\-I\end{pmatrix}.\tag{5}$$

Direct multiplication gives $BP=PA$. Induction gives $B^jP=PA^j$ for every j, including zero. Its top block implies

$$ (A^j)_{ii}=(B^j)_{i^+,i^+}-(B^j)_{i^+,i^-}.\tag{6}$$

Each term on the right is a nonnegative integer walk count. Equation (6), not a floating-point surrogate, is the adapter contract. It works also for negative diagonal entries or loops by treating the corresponding inter-sheet connection correctly. I use two queries per original basis index, through the maximum order, then sum their differences. I do not change the meaning of a negative amplitude into positive path multiplicity; signs are restored by subtraction.

The study calls the byte-identical GIGI primitive archived in the arithmetic-spectrum branch, using a new small local Rust adapter. All 624 moments (13 per block, including order zero) agree with independent integer matrix powers. A separate audit reconstructs the matrices via $2\operatorname{SWAP}-I$ and derives the moments again from integer characteristic polynomials via Newton identities. A planted frustrated triangle detects discarding a sign: the true and unsigned third moments differ. The adapter does no quantum computation or remote engine work.

### 3.2 Three screens

**Gershgorin.** The lower endpoint $\min_i(H_{ii}-\sum_{j\ne i}|H_{ij}|)$ exceeds U only if the whole block is safely above U.

**Power sums.** Because $y_i\ge0$, if $m_k<T^k$ then $\max y_i<T$, hence (4). A false inequality is not evidence for a low state. Orders 2,4,6,8,10,12 were fixed.

**Full atom-removal (Christoffel).** For even k=2s, let $z(y)=(1,y,\ldots,y^s)^T$ and $Q=(m_{i+j})_{i,j=0}^{s}$. This Hankel matrix satisfies $Q=\sum_i z(y_i)z(y_i)^T$. At any eigenvalue $y_i$, even a simple one, $Q-z(y_i)z(y_i)^T\succeq0$. If Q is positive definite, congruence by $Q^{-1/2}$ implies

$$K(y_i)=z(y_i)^TQ^{-1}z(y_i)\le1.\tag{7}$$

Therefore if $f(y)=K(y)-1$ is positive at T and has no real zero on $[T,\infty)$, there is no atom there. The implementation checks these properties in exact rational arithmetic. A singular Q causes this version of the test to abstain; a separate rank-closure extension is possible but was not used. These are established moment bounds, not a new theorem about moment matrices. In particular the full atom-removal condition is related to Barreras et al.'s [measure-theoretic walk bounds](https://doi.org/10.1016/j.laa.2021.04.023), and the Christoffel function is classical ([Pauwels, Putinar and Lasserre](https://doi.org/10.1007/s10208-020-09451-2)).

It matters that Q is formed from the counting measure. For a single reference-state measure, an atom has weight $|\langle\phi_i,\psi\rangle|^2$, possibly zero. For example, H=diag(-2,1) with starting state (0,1) sees only energy 1. The all-spectrum test correctly does not exclude H at U=0. A single seed's weighted moments cannot repair this blind spot by computing more terms.

## 4. Reproducing the known solvers first

The complete numerical receipts are [here](baseline-receipt.json) and [here](helike-replay.json); the reference Hamiltonians, normalizations and acceptance thresholds were in the registration.

1. Reduced H2 electronic structure: IBM's [one-qubit module](https://qiskit.qotlabs.org/learning/modules/computer-science/vqe) supplies a fixed small Hamiltonian and its nuclear term. The Ry circuit prepares $(\cos(\theta/2),\sin(\theta/2))$, and the expectation is minimized from three starting values. Both ideal VQE and classical diagonalization recover total -1.1459768547627318 Hartree, up to roundoff, within 1e-8. No device-level performance is reproduced.
2. IBM's [12-spin Krylov example](https://eu-de.quantum.cloud.ibm.com/docs/en/tutorials/krylov-quantum-diagonalization): only the one-excitation space is being tested; for this normalization its matrix is $11 I-2L_{\rm path}$, and its lowest eigenvalue is $7-4\cos(\pi/12)=3.136296694843727$ approximately. The initial bit string's reference energy is 7. The circuit first-row expectations match the published printed values within 0.000681 and Krylov energy estimates at dimensions 1--5 within 5.525e-9. The late ill-conditioned dimension-10 Toeplitz estimate differs from the published approximate value by about 1.58e-5. Neither is the exact floor.
3. Four-spin Heisenberg ring: independent Pauli and bit-basis assembly reproduce the spin-normalized spectrum -2 (once), -1 (three), 0 (seven), +1 (five). The control distinguishes Pauli normalization from the spin-operator convention. See Viefers et al. [Physica E 21 (2004), Section 9.5](https://users.jyu.fi/~pekkosk/resources/pdf/viefers_physicae_04.pdf).
4. The saved Helike finite matrices are diagonalized independently with their Gram matrices. Vacuum-subtracted projections into whole degenerate levels recover the registered scalar/tensor weights at all three couplings. This is not independent reassembly of a physical operator or a new cutoff-convergence run.

### 4.1 Quantum Krylov calculation in the panel

The local simulator uses $v_j=U_{\Delta t}^j\psi$, where $\Delta t=\pi/M$ and $U_{\Delta t}$ is a second-order symmetric bond product with five repetitions per time step. Each local gate is exactly

$$ e^{-it(XX+YY+ZZ)}=e^{it}\big(\cos(2t)I-i\sin(2t)\operatorname{SWAP}\big).\tag{8}$$

This identity follows from $\operatorname{SWAP}^2=I$. I checked the gate independently against the bond matrix exponential. Each gate preserves the declared symmetries. For approximate time evolution I compute the actual projected matrices $S_{ij}=\langle v_i,v_j\rangle$, $K_{ij}=\langle v_i,Hv_j\rangle$, rather than assuming exact Toeplitz dependence. At each registered dimension r, solve

$$Kc=ESc,\qquad \min\frac{c^*Kc}{c^*Sc}.\tag{9}$$

Small Gram eigenvalues are discarded at the prescribed relative cutoff 1e-10. The reported energy comes from the reconstructed normalized vector, not just a potentially ill-conditioned generalized eigenvalue. The separate exact-time statevectors isolate product-formula error from the finite Krylov subspace error. The independent audit uses an SVD instead of the original Gram eigendecomposition; its maximum Ritz energy discrepancy is 2.433e-9 over the full saved dimension-10 statevector sets. A numerical Ritz value is not by itself an interval-certified upper bound suitable for arbitrary hardware measurements.

All policies share these exact settings and seed selection. The unfiltered policy runs both sectors; screening policies would omit only exactly excluded sectors. In practice I simulated all sectors once to score the counterfactual workloads fairly. No jobs were actually submitted to a quantum processor.

## 5. What worked and where the experiment stopped

| Method | Sector jobs (out of 48) | Floors within 0.05 (out of 24) |
|---|---:|---:|
| Unfiltered | 48 | 22 |
| Gershgorin | 48 | 22 |
| Plus power sums | 48 | 22 |
| Plus full atom-removal | 46 | 22 |

The 4.17% reduction fails the registered 25% threshold. There are no erroneous exact exclusions. In the two positive cases:

| Case | Rival parity | U | Rival floor, numerical | First certified order |
|---|---:|---:|---:|---:|
| n6-08 | - | -21 | -20.86748302446 | 12 |
| n8-06 | - | -27 | -25.66435327786 | 8 |

The independent audit proves the strict inequalities by exact positive leading principal minors of the shifted matrices H_s-U I and independently counts the required polynomial roots by Sturm sign variations. None of these decisions rests on the rounded rival energy in the table. The full receipts preserve polynomial coefficients, exact moments, threshold values and audit results.

### 5.1 The strongest diagnosis in the run

The necessary and sufficient exact condition for this particular screening question is positive definiteness of H_s-U I. It was independently checked for all 48 blocks, including those that did not receive a certificate. There are only two positive-definite shifted blocks, precisely those found by the full atom-removal procedure. Put differently, on this panel and at the frozen U, the moment procedure had already found all possible strict exclusions. Increasing the walk budget with the same U cannot change that answer.

Let $e_*<e_{\rm rival}$, $g=e_{\rm rival}-e_*$, and $\epsilon_U=U-e_*\ge0$. Equation (4) can succeed for the rival exactly when

$$ \epsilon_U<g.\tag{10}$$

The initial upper energy must be more accurate than the separation between sectors. The difficulty in this panel was that the trial excess exceeded the separation in 22 of 24 cases. This diagnosis is specific to the chosen incumbent and strict exclusion target. A better incumbent immediately changes the mathematical question.

### 5.2 The state-preparation limitation

The geometric MATCH state has mean squared overlap 0.30445 with the sector's lowest level, compared with 0.22407 for CAT and 0.21540 for FIXED. Yet MATCH reaches the sector floor within tolerance in 35/48 cases; both others do so in 38/48. An improved mean overlap is not an improvement in reliability.

The clearest counterexample is n8-03. In the true lowest (-) parity sector, the CAT seed has the lowest trial energy (-22), but squared ground-space overlap approximately 0.005513. The exact-time dimension-10 Krylov result misses the sector floor by 2.34119. The FIXED and MATCH seeds have worse trial energies (-9 and 0), yet their respective exact-time errors are about 0.93054 and 0.38896. All three miss the sector target; no alternative seed rescues this result within the existing budget. This is a useful, concrete reason not to choose a seed solely by expectation. It is a comparison of archived values, not a newly optimized probe.

### 5.3 No speed claim

The two exclusions reduce the study's abstract real matrix-element budget from 9600 to 9200. The proxy is not a number of hardware circuits, shots, gates or seconds. In fact the observed summed time for native graph-walk calls (1.275 s including process overhead) is far greater than the direct dense solves (0.0117 s) at these sizes. Independent Python moment recurrence takes 0.885 s. Even before the rest of the quantum algorithm, the explicit trace enumeration is the wrong architecture for a speed claim in this setting. I have not compared a mature larger-scale tensor-network or electronic-structure implementation. No industrial advantage follows from these tiny fixtures.

## 6. Retrospective diagnostic: a better incumbent may be enough

The saved receipt contains the Ritz values at each prefix r=1,2,4,6,8,10 for every selected seed. Without rerunning any operator or certificate, I asked a small diagnostic question: if I start in the sector with the better initial exact energy (break ties toward +), how often would a saved early Ritz energy already lie below the *true* other sector floor?

The first sector is the actual lower one in 15 of 24 cases (six initial trial ties). For the following table the other sector's independently computed floor is used **only as an oracle for retrospective scoring**. Let $\widehat U_r$ be the minimum of the recorded starting bound and that sector's recorded finite-precision Ritz value at r. Count $e_{\rm other}-\widehat U_r>\eta$. These are numerical eligibility ceilings, not new certificates. In particular, a hardware estimator must first replace $\widehat U_r$ by a valid upper bound, and the rival must acquire its own lower certificate; neither requirement was tested under the altered thresholds.

| Prefix r | Margin > 0 | Margin > 0.05 | Margin > 0.10 |
|---:|---:|---:|---:|
| 1 | 2 | 2 | 2 |
| 2 | 10 | 9 | 9 |
| 4 | 14 | 14 | 14 |
| 6 | 15 | 15 | 14 |
| 8 | 15 | 15 | 15 |
| 10 | 15 | 15 | 15 |

The table is generated by [archive_diagnosis.py](archive_diagnosis.py) from `results.json` alone; exact input hash and per-case margins are in [archive-diagnosis.json](archive-diagnosis.json). It is not a changed-threshold evaluation. If every one of the 15 margin-positive rival cases could be certified cheaply after measuring the first sector, a best-case two-sector workload would be 33 sector jobs rather than 48 (31.25% reduction). That number assumes success at all 15 oracle-eligible cases and ignores the cost of incumbent refinement and certification; it is an arithmetic ceiling for this first-sector ordering, not a claim of achievable savings. The registered result remains 46 jobs. The positive margin already apparent by r=2 or 4 is the reason to consider a prospective adaptive study rather than abandon the question entirely.

## 7. A locality obstruction and a possible cheaper moment route

There is a structural constraint on this experiment that also matters for scaling the original algorithm. Let $P_m$ denote the weight n/2 projector. Since the Hamiltonian and F preserve the subspace and commute, the parity moments can be written without separately constructing the two parity bases:

$$ m_j^{\pm}=\tfrac12\big(\operatorname{tr}(P_m A^j)\pm\operatorname{tr}(P_m FA^j)\big).\tag{11}$$

Here A=MI-H on the full computational-basis space. Its restriction to the declared sectors is exactly the shifted matrix used earlier. Each Pauli product appearing in the expansion of $A^j$ has a bit-flip mask of Hamming weight at most 2j, since a term of (1) flips at most two computational bits and the identity or Z terms flip none. The trace with F in (11) only receives contributions from words that flip **every** one of the n bits: multiplication by F must return a bit string to itself, and a nontrivial remaining bit flip has zero diagonal. Therefore

$$ j<n/2\quad\Longrightarrow\quad m_j^+=m_j^-.\tag{12}$$

This follows solely from locality and the precise flip symmetry. The converse need not hold: cancellations may cause equality at later orders too. The analogous implication for terms flipping at most q bits is j<ceil(n/q). For the registered n=6,8 this prohibits parity distinction before orders 3 and 4. For this family at n>24 it prohibits any distinction at the entire original maximum order 12. With the same valid U, an identical trace-prefix-only rule cannot eliminate one parity while retaining the other. It cannot safely eliminate both. This is an exact obstruction for that information source, not a lower bound on every possible quantum algorithm. I do not claim priority for this elementary locality argument.

### 7.1 The first possible contrast is a signed matching sum

For the particular isotropic exchange Hamiltonian (1), put n=2k and let $\mathcal M(G)$ be its underlying graph's perfect matchings. At the first possible distinguishing order, the contrast has the exact expression

$$ m_k^+-m_k^-=(-4)^k k!\sum_{D\in\mathcal M(G)}\prod_{\{i,j\}\in D}J_{ij}.\tag{12a}$$

To see why, expand $\operatorname{tr}(P_m FA^k)=\sum_{|b|=k}(A^k)_{\bar b,b}$ in computational-basis transitions. Reaching the complement in k moves requires every move to flip two distinct bits, each site exactly once. No diagonal term can contribute at this order. Thus the moved edges are disjoint pairs covering the whole graph, a perfect matching. For a matching to be traversable, each pair initially contains one up and one down spin. There are $2^k$ such initial configurations, all in the declared weight-k space. Each exchange contributes the off-diagonal amplitude $-2J_{ij}$ of A. The k disjoint exchanges may be ordered in $k!$ ways with the same product, giving (12a). Absent edges contribute zero, and signs of J must be retained. The sum is the weighted hafnian of the symmetric coupling matrix with zero diagonal. It may vanish by cancellation even when perfect matchings exist. The proof does not identify which block has the lower spectral floor from this one moment.

I checked this separate identity by enumerating signed perfect matchings against the existing archived moments, not by recomputing a Hamiltonian or its walks. Every one of the 24 exact comparisons agrees. All twelve six-spin records first differ at order 3; eleven eight-spin records first differ at order 4 and the remaining record n8-09 at order 5. Its signed matching sum is exactly zero. For the certified n6-08 case the sum is -73, giving a contrast of 28032; for n8-06 it is 51, giving 313344. The byte-reproducible [matching check](locality_check.py) and [receipt](locality-check.json) retain every value. These are checks of a derived identity on pre-existing cases, not prospective evidence of a faster procedure. The proof and the cancellation suggest a more targeted GIGI computation of the earliest available information, and also remind me that a single distinguishing moment need not decide the floor.

### 7.2 The full trace without enumerating the Hilbert basis

It also suggests how to avoid the exponential basis enumeration in (6). Write a canonical Pauli word as $i^aX^uZ^v$ with binary masks u,v, and keep its accumulated coefficient in the Gaussian integers. Its weight-subspace trace is zero unless u=0; for u=0 it is

$$ i^a\sum_{r=0}^{w}(-1)^r\binom{w}{r}\binom{n-w}{n/2-r},\qquad w=|v|.\tag{13}$$

Use the convention that a binomial coefficient is zero outside its admissible range. The formula follows by choosing r set bits among the w sign-flipping Z positions and n/2-r among the remaining positions. For the F-weighted trace, the identical sum applies only when u is the all-ones mask. Left multiplication by F changes the X mask, not the Z mask phase in this ordering. Equation (11) then gives the two unnormalized moments. This is an exact character-projection formulation of the same counting problem.

A future implementation could collect Pauli words with the same canonical masks and phases, exploit local support, share common moments across symmetry sectors, and use GIGI to store the resulting coefficient ledger and certificates. It would be a new algebra-aware adapter or primitive, rather than claiming the current graph-walk verb already does arbitrary Pauli algebra. The number of distinct words can still grow exponentially (at most 4^n masks up to phase); locality and cancellations must earn any proposed reduction. There is no measured scaling advantage yet. A conventional exact symplectic Pauli multiplication implementation must be an equal comparator. The proposed algorithm also needs a useful physical symmetry with manageable distinguishing order; global flip parity alone is a poor choice for a fixed short budget at large n.

## 8. The mathematical changes I would try next

### 8.1 First improve the energy, then try to remove the rival

For a known sector and any trial subspace spanned by columns V, the projected Rayleigh minimum is an upper bound for that sector's floor. Enlarging the span cannot increase the minimum. The smallest of valid upper bounds across sectors is a valid global incumbent. I would first compare inexpensive conventional Rayleigh--Ritz over CAT/FIXED/MATCH together rather than select one; coefficients can be rounded to rationals and the final quotient checked exactly on integer fixtures. A cost-aware algorithm should account for determining the pairings and all cross-matrix elements. On larger systems the relevant comparison is against tensor-network or selected-configuration techniques, not brute-force state enumeration.

Then use early quantum Krylov estimates to update the incumbent. At each step, a valid U is nonincreasing. A sound previously established exclusion remains sound as U decreases, since $e_s>U_{\rm old}\ge U_{\rm new}$. Recheck unresolved rivals against the tightened threshold. If U comes from hardware, it needs an error bound rather than optimistic use of the reported Ritz value.

One way to make that last statement precise is to bound the two projected matrices. Suppose true S,K satisfy operator-norm error bounds $\|S-\widehat S\|\le\delta_S$ and $\|K-\widehat K\|\le\delta_K$ on the common coefficient space, with measurement, implementation and arithmetic errors included. Choose M with $H+MI\succeq0$. For any nonzero coefficient c with $d_-=c^*\widehat S c-\delta_S\|c\|^2>0$, we have the conservative upper bound

$$ U(c)=\frac{c^*(\widehat K+M\widehat S)c+(\delta_K+M\delta_S)\|c\|^2}{d_-}-M.\tag{14}$$

Indeed the true shifted numerator is nonnegative, is bounded above by the numerator in (14), and the denominator is bounded below by $d_-$. The shift avoids a sign mistake when taking the ratio of interval endpoints. This bound assumes the true pair is formed from the same admissible physical trial columns, $S=V^*V$ and $K=V^*HV$; inconsistent overlap and energy measurements or unaccounted symmetry leakage do not establish such a pair. The bound is valid for the actual state $Vc$ (not merely the computed generalized eigenvalue). If implemented with finite-shot confidence intervals, the resulting label is probabilistic with an explicitly allocated total failure probability; arbitrary device bias is not controlled by shot statistics. Intervals must hold simultaneously for the retained subspace, including data-dependent c. If the denominator guard fails, withhold the update. Equation (14) is a derivation and is not yet implemented in this study.

### 8.2 Buy informative starting states, not only more depth

An initial state's Rayleigh value is its mean spectral energy, not its low-energy weight. The n8-03 case is a concrete example. Given a fixed total budget, compare multiple complementary reference states against one long Krylov sequence. A block Krylov space can use spans of $\{e^{-ij\Delta tH}\psi_a\}_{a,j}$ and exploit their different spectral support. If a small set of states has already-observed responses that agree, choose a new state or evolution that distinguishes the remaining hypotheses; do not declare agreement to be proof of the missing sector.

Multireference quantum Krylov is already established, e.g. Stair, Huang and Evangelista, [JCTC 16 (2020), 2236--2245](https://doi.org/10.1021/acs.jctc.9b01125). Lin and Tong's [near-optimal ground-state preparation](https://quantum-journal.org/papers/q-2020-12-14-372/) provides a strong filtering comparator under overlap and gap assumptions. A proposed contribution here would need to be a precisely specified decision rule coupling independent rival exclusion, adaptive incumbent bounds and information acquisition, with comparatively fewer resources. Neither multireference Krylov nor spectral filtering is new. Equal numbers of states are not equal resources if preparation, controlled evolution, cross overlaps or shots differ.

If a filter is used to improve overlap, its preparation success probability must be included. In the ideal independent phase-estimation sampling picture, a ground overlap p yields probability $1-(1-p)^R$ of seeing at least one ground outcome in R trials under exact resolvability. It does not prove that a lower unseen level is absent. In the extreme p=0 case no number of repetitions fixes that reference.

### 8.3 Compute certificate information economically and with error margins

For exact structured small operators, (11)--(13) are worth testing against (5)--(6). Another candidate is a rigorous local lower bound. If a sector-restricted calculation admits $H=\sum H_a$ with each $H_a\succeq \ell_a I$ on the declared space, then $H\succeq (\sum\ell_a) I$ and $\sum\ell_a$ is a lower bound. Overlapping cluster contributions must sum to the original H exactly, including interaction weights. A globally unconstrained local bound is valid for both sectors but may not distinguish either; sector-dependent bounds require compatible constraints. Established Anderson bounds and semidefinite/marginal relaxations already follow this direction ([Baumgratz and Plenio, NJP 14 (2012) 023027](https://doi.org/10.1088/1367-2630/14/2/023027); [Barthel and Huebener, PRL 108 (2012) 200404](https://doi.org/10.1103/PhysRevLett.108.200404)). They belong in the conventional comparator set.

For uncertain moments, do not insert rounded estimates into an exact Sturm test. A simple sufficient alternative is a fixed polynomial p of degree s, verified to satisfy $|p(y)|\ge1$ for all $y\ge T$, with a rigorously bounded counting-measure squared norm

$$ \sum_i p(y_i)^2=c^TQc<1.\tag{15}$$

An atom above the threshold would contribute at least one to the sum, contradicting (15). If moment intervals satisfy $|m_j-\widehat m_j|\le\epsilon_j$, the upper bound for the left side is $c^T\widehat Qc+\sum_{i,j}|c_ic_j|\epsilon_{i+j}$. Propose c from a noisy calculation but independently certify the polynomial tail and this error budget. This sufficient rule can be weaker than the exact full atom-removal test; quantify refusal rather than silently treating it as the same test. Affine rescaling of y can improve numerical conditioning and interval propagation. It does not change the exact full Christoffel kernel test at a given degree, because polynomial coordinates then differ by an invertible linear transformation.

This is also a warning about using a quantum estimator for the trace. A maximally mixed state produces normalized moments $m_j/d_s$. A simple eigenvalue then has mass $1/d_s$, not one. To resolve a fixed absolute counting-measure margin through that normalized trace may require absolute error proportional to $1/d_s$; naive bounded independent samples can have quadratic reciprocal-precision cost. A localized seed cannot substitute for this trace. The cost of preparing the symmetry-resolved trace state, coefficient normalization, estimation accuracy and readout must be included. A quantum amplitude-estimation or polynomial-filtering routine could be studied, but no polynomial-time advantage follows just by replacing a classical trace with a quantum one.

## 9. Proposed next registration (not run)

I would limit the next feasibility stage to one fresh frozen panel and keep the old 24 cases only as development diagnostics. The goal is specifically to attack the bottlenecks isolated above, not to reproduce the attractive post-hoc table.

1. **Incumbent arm.** Compare single-best fixed Rayleigh seed, small exact multireference trial span, and leader-first quantum prefixes with certified upper bounds. Fixed prefix budget, predetermined first-sector choice and ties, no use of rival truth during a decision. Recheck the rival only at predeclared budget points. Measure how many exact exclusions occur and how much work the incumbent cost to tighten.
2. **Certificate arm.** Compare exact signed-lift moments with exact Pauli-word projected moments, Gershgorin, the full atom-removal comparator, and a rigorous local or variational lower-bound baseline. Plant cases where one low eigenstate is invisible to a starting vector, equal floors, signed-path cancellation, and global-flip indistinguishable low moments. Never certify from a missing or nonconverged calculation. Confirm all decisions independently on small matrices.
3. **Probe arm.** Compare single-reference and common-budget multireference Krylov, with matched conventional adaptive selection and random probe order. Compare maximum retained Krylov dimension, actual number of overlap/Hamiltonian entries, elementary gates/depth, shots at fixed precision, lower-level overlap diagnostics where truth is available, and incorrect or unresolved outputs. Ground energy error and state or response accuracy stay separate.
4. **Useful target.** If the fresh spin panel supports a cost advantage under matched methods, move to a documented small electronic-structure instance with real spin-state or excitation-energy relevance, then a published larger active-space benchmark. [Chemically decisive benchmarks on the path to quantum utility](https://arxiv.org/abs/2601.10813) discusses FeS and iron-sulfur clusters among other systems; open benchmark integrals and physically correct symmetry definitions must be selected and pinned before computation. A reduced toy Hamiltonian is not a calculation of a real catalyst's performance. Strong classical full configuration interaction, DMRG, selected CI or other appropriate active-space methods and established quantum Krylov/phase-estimation comparators are required according to the system and scale.

The go/no-go rule should use sealed inputs, zero wrong deterministic exclusions, declared confidence for any statistical exclusions, an equal target energy or response tolerance, and a material reduction in total work against both a conventional identical-incumbent scheduler and the strongest relevant classical method. Specifically, report both the exact oracle ceiling (truth stage only) and actual achieved certification, with the entire cost of preparing/certifying the incumbent. Stop if the only apparent advantage comes from reusing a more expensive classical solve, weakening the comparator, or assuming free quantum data loading and error correction. The [Microsoft QDK resource estimator](https://learn.microsoft.com/en-us/azure/quantum/install-run-resource-estimator) is an available local tool for a later fault-tolerant resource model once the actual circuits and error requirements are established; no such estimate is claimed here.

## 10. Position and limits

The registered feasibility result is bounded and negative against its own main criterion. The positive part is the exact transfer of a spectral certificate and signed counting primitive to a different class of operator. The strongest new question from the evidence is not whether we can reproduce more short moments. It is whether we can obtain substantially better upper bounds early enough, and prove an entire competitor's floor cheaply enough, that the combined process outperforms conventional state selection and calculation. The retrospective diagnostic shows where to look; the symmetry observation explains why some moment strategies will fail at scale.

I would not yet present this to NSF as a demonstrated quantum advantage. The next paper-worthy result would be a justified algorithmic and resource advantage on a held-out, physically meaningful task with all of the costs counted. The next proposed research is not authorized by this note. No new experiments, cloud use or quantum hardware are required to examine these ideas now.

## Evidence and verification

- [Original registration](REGISTRATION.md), [first-run results](RESULTS.md), and [reproduction guide](README.md).
- [Full frozen per-case ledger](results.json), [controls](controls.json), [independent audit](independent-audit.json), and [archive-only diagnostic](archive-diagnosis.json).
- [Original byte-level manifest](SHA256SUMS), [review and publication manifest](REVIEW-SHA256SUMS). Original benchmark, run and audit files have not been rewritten. The added diagnostics read only saved numbers and coupling lists and reproduce byte for byte.
- The two earlier research archives remain pinned in the registration, including the published GIGI walk primitive. All new source, data and verification artifacts for this feasibility study are in this folder. No private client data, commercial hardware identifiers or credentials enter the packet.
