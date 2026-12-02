# The upper edge softens: results

Bee Rosa Davis · 2 December 2026 · Results of
[Does the upper edge soften? Registration](the-upper-edge-softens-prereg-2026-12-02.md) (committed before this
computation)

**COMPUTED.** The upper edge does soften, as predicted. With Helike present, it becomes an avoided crossing at
second order. Five of the six registered gates pass. **P4 fails as registered.** My registration did not foresee
that her sector-4 copy comes as a pair, and that cost me a factor of $\sqrt2$ in the predicted gap. A post-hoc
analysis, labelled as such, explains the miss: the pair splits into one combination that softens and one that
a second half-turn protects.

## Registered gates

| | result | gate |
| --- | --- | --- |
| U0: charge in sector 4 | exactly one sign pattern commutes; the charge-4 state has the closed-form twist eigenvalue to $1.6\times10^{-15}$; the edge reproduces the archive, $-0.37158172515020$ against $-0.3715817251504504$ (difference $2.4\times10^{-13}$) | pass |
| U1: the half-turn survives; twist and rival are both even | commutator $2.2\times10^{-15}$; both $+1$ | pass |
| U2: same eigenvalues for $h_1$, $h_2$, $\pm a$ | spread $4.6\times10^{-14}$ | pass |
| P1: nothing at first order | $2.9\times10^{-17}$ relative | pass |
| P2: a second-order twist–rival coupling exists | present: $|w|=0.067567$ ($3.1\times10^{-4}$ relative) | pass |
| P3: the effective matrix reproduces the exact eigenvalues | $1.3\times10^{-7}$ relative | pass |
| P4: smallest gap $=2|w|a^2$ | predicted $0.13513$; at $a=10^{-2}$ the selected pair gave $0.19111$, and at $5\times10^{-3}$ it selected a different pair | **FAIL** |

**The degenerate set had three states, not two.** The twist at charge $+4$ has an exact partner at charge $-4$:
the same eigenvalue at every $x$ I checked, matching the closed form. The registration said extra states would
be reported and included. My first run only handled two, so P2 came back empty. I extended P2 to the charge basis
$\{+4,-4,0\}$ as written and changed no thresholds. Both twist–rival entries are $0.067567$, and the
twist–partner entry is $1.6\times10^{-15}$. That last one is zero, as it should be: charge 8 needs four steps of 2.

**Why P4 failed.** With two twists, "the twist" in P4 is not one state. The rival couples to one combination of
the pair with strength $|w_b|=\sqrt{|w_{+4}|^2+|w_{-4}|^2}=\sqrt2\,|w|$, so the true gap is
$2|w_b|a^2=0.19111\,a^2$. At $a=10^{-2}$ the selection happened to pick that pair and measured $0.19111$. At
$5\times10^{-3}$ it picked the other combination instead. The registered coefficient was wrong by $\sqrt2$, and
the selection rule was ill defined. I keep P4 scored as a failure.

P5 is report-only. Reading the twist's weight on one charge state is meaningless when the floor is a degenerate
pair, so I read it on the pair. The floor goes from twist-pair weight $0.99999$ on the left to $10^{-11}$ on the right
at $a=0.01$. The visible handover window is $0.001$ wide at $a=0.2$ and $0.013$ at $a=0.5$. At smaller $a$ the
0.001 grid was too coarse to see it.

## Post hoc: one combination softens, the other is protected

**Not registered.** It is in `upper_posthoc.py`, and nothing in it was predicted in advance.

- **H1 (the soft half).** The rival couples to one combination $b$ of the twist pair. The smallest gap between $b$ and the rival, divided by $a^2$, is $0.19111$, $0.19111$ and $0.19113$ at $a=10^{-2}$, $5\times10^{-3}$ and $2.5\times10^{-3}$, against $2|w_b|=0.191107$.
- **H3 (the protected half).** A half-turn about axis 1 (frame, gauge and its action on $V_4$) commutes with the operator to $3\times10^{-16}$, with and without Helike present. It gives $b$ and the rival $+1$ and the orthogonal combination $d$ $-1$. The coupling of $d$ to the rival is $2.8\times10^{-17}$. So $d$ can never mix with them.
- **H2.** I first expected $d$ to cross the rival. It does not cross anything near the edge. It sits exactly between the two branches of the avoided pair, a distance of about $|w_b|a^2$ from each.
- **H4 (the handover).** The twist-pair weight of the sector-4 floor hands over across a window of width $\tfrac{16}{3}|w_b|a^2/|\partial_x(\text{rival}-\text{twist})|$, with $\partial_x=-11.026$. Measured over predicted: $0.995$, $1.005$, $1.02$ and $1.24$ at $a=0.05$, $0.1$, $0.2$ and $0.5$. My first version of this formula used the half-width; its ratios all came out at 2, and I corrected it.
- **The centre moves a little.** It moves to larger $x$, by about $0.073\,a^2$. At the top her band gains a little, at second order.

## What it says

The two edges answer her presence in different ways.

| | lower edge | upper edge |
| --- | --- | --- |
| meeting | Helike (charge 2) and rival (charge 1), sector 0 | twist pair (charge $\pm4$) and rival (charge 0), sector 4 |
| half-turn | opposite signs | same sign |
| with Helike present | stays a true crossing, moves by $0.647\,|a|$ toward her | becomes an avoided crossing, gap $0.191\,a^2$; hands over across a window $\propto a^2$ |
| order | first, with a kink | second, smooth |

At the bottom she loses sharply and sooner. At the top she does not lose at a point any more: half of her
sector-4 pair hands over to the rival smoothly, and the other half is held apart by a symmetry I had not named
before today.

**Not claimed.** As before, $M+ah$ is a field with given content, read by its Hessian. I tested sector 4 only. I
did not check that no other sector takes over the top edge at finite $a$.

## Receipts

- [`upper.py`](../../research/charge-parity-20261202/upper.py) is the registered test and writes `upper.json`. After the first run, P2 was extended to the three-state set the registration said to include, and P5 was read on the twist pair. No threshold or registered quantity changed.
- [`upper_posthoc.py`](../../research/charge-parity-20261202/upper_posthoc.py) writes `upper_posthoc.json`. It is post hoc and labelled so.
