"""Figures for *The Six Shapes of the Small Room*. Every number comes from a closed form in the paper or a committed
receipt; nothing is fitted. usage: python make_figures.py   (writes figures/*.pdf and figures/*.png)

Palette (the house colours of ../dgstyle.tex, validated for colour-vision deficiency): one colour per shape, fixed in
every figure. competitor = chord blue, Helike = tangent orange, breathing partner = arc green, charge-1 pair = blend
violet. Line style and direct labels are second channels for print."""
import json
import math
from fractions import Fraction
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)

INK, MUTED, RULE = "#1F2328", "#5A5F66", "#C9CDD2"
COMP, HEL, PART, PAIR = "#2A78D6", "#EB6834", "#1BAF7A", "#6250D6"

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Palatino", "TeX Gyre Pagella", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.grid": True, "grid.color": RULE, "grid.linewidth": 0.4, "grid.alpha": 0.7,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
})

T = 3.0
U = 1 / math.sqrt(T)
OMEGA = np.array([math.sqrt(T), U, U])
S = OMEGA.sum()
W_C = 0.5 * (math.sqrt(T + 8) - math.sqrt(T))
W_H = 2 / math.sqrt(T)
MU_P = 0.5 * (math.sqrt(T + 8) + math.sqrt(T))
W_PAIR = math.sqrt(T) + 1 / math.sqrt(T)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png", dpi=220)
    plt.close(fig)


# ---------------------------------------------------------------- Hessian of W at q_MC (g = 1), numerically
def W(q, g=1.0):
    return 0.5 * sum(OMEGA[k] * q[k] @ q[k] for k in range(3)) - g * np.linalg.det(q)


def hessW(q0, h=1e-4):
    x0 = q0.reshape(-1); H = np.zeros((9, 9))
    f = lambda x: W(x.reshape(3, 3))
    for i in range(9):
        for j in range(9):
            e = np.zeros(9); e[i] = h; d = np.zeros(9); d[j] = h
            H[i, j] = (f(x0 + e + d) - f(x0 + e - d) - f(x0 - e + d) + f(x0 - e - d)) / (4 * h * h)
    return 0.5 * (H + H.T)


QMC = np.diag([U, 1.0, 1.0])
JW = hessW(QMC)
ev, EV = np.linalg.eigh(JW)


def mode(target, prefer=None):
    """Eigenvector of Hess W with eigenvalue `target`. For a degenerate eigenvalue, return the member closest to the
    matrix `prefer` (its projection onto the eigenspace), so the figure is deterministic."""
    idx = np.where(np.abs(ev - target) < 1e-6)[0]
    if prefer is None or len(idx) == 1:
        k = int(np.argmin(np.abs(ev - target)))
        return EV[:, k].reshape(3, 3), ev[k]
    B = EV[:, idx]
    v = B @ (B.T @ prefer.reshape(-1))
    return (v / np.linalg.norm(v)).reshape(3, 3), target


# ---------------------------------------------------------------- Figure 1: the six shapes as cross-sections
def section(q, i, j, n=240):
    """Cross-section of the colour-invariant shape {x : x^T G^{-1} x = 1}, G = q q^T, in the plane of axes i, j."""
    Gi = np.linalg.inv(q @ q.T)
    B = Gi[np.ix_([i, j], [i, j])]
    th = np.linspace(0, 2 * np.pi, n)
    d = np.stack([np.cos(th), np.sin(th)])
    r = 1 / np.sqrt(np.einsum("ik,ij,jk->k", d, B, d))
    return r * d[0], r * d[1]


def fig_six_shapes():
    comp, _ = mode(-W_C)
    part, _ = mode(MU_P)
    hel, _ = mode(W_H, prefer=np.eye(3)[:, [1]] @ np.eye(3)[[1], :] - np.eye(3)[:, [2]] @ np.eye(3)[[2], :])
    pair, _ = mode(W_PAIR, prefer=np.eye(3)[:, [0]] @ np.eye(3)[[1], :] + np.eye(3)[:, [1]] @ np.eye(3)[[0], :])
    # choose the Helike member that is diagonal (E22 - E33) and the pair member that tilts in the (1,2) plane
    cols = [
        (comp, COMP, "competitor", "breathes", f"charge 0,  $\\omega_C={W_C:.3f}$"),
        (hel, HEL, "Helike", "twists", f"charge $\\pm2$,  $\\omega_H={W_H:.3f}$"),
        (part, PART, "partner", "breathes against", f"charge 0,  $\\mu_+={MU_P:.3f}$"),
        (pair, PAIR, "charge-1 pair", "tilts", f"charge $\\pm1$,  $\\sqrt{{t}}+1/\\sqrt{{t}}={W_PAIR:.3f}$"),
    ]
    planes = [((0, 1), "across: axis 1 (stretched)\nup: axis 2"), ((1, 2), "across: axis 2\nup: axis 3\n(the two equal axes)")]
    fig, axes = plt.subplots(2, 4, figsize=(6.8, 3.55))
    eps = 0.30
    for c, (u, col, name, verb, sub) in enumerate(cols):
        un = u / np.linalg.norm(u)
        for r, ((i, j), plab) in enumerate(planes):
            ax = axes[r, c]
            x, y = section(QMC, i, j); ax.plot(x, y, color=MUTED, lw=0.9)
            x, y = section(QMC + eps * un, i, j); ax.plot(x, y, color=col, lw=1.7)
            x, y = section(QMC - eps * un, i, j); ax.plot(x, y, color=col, lw=1.1, ls=(0, (3, 2)))
            ax.set_aspect("equal"); ax.set_xlim(-1.45, 1.45); ax.set_ylim(-1.45, 1.45)
            ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
            for sp in ax.spines.values(): sp.set_visible(False)
            ax.axhline(0, color=RULE, lw=0.4, zorder=0); ax.axvline(0, color=RULE, lw=0.4, zorder=0)
            if c == 0:
                ax.text(-1.45, 0, plab, fontsize=6.6, color=MUTED,
                        ha="right", va="center", rotation=0)
            if r == 0:
                ax.set_title(name, fontsize=9.5, color=INK, weight="bold", pad=30)
                ax.text(0, 1.55, f"{verb}\n{sub}", fontsize=7.0, color=MUTED, ha="center", va="bottom", linespacing=1.25)
    fig.text(0.5, 0.06, "grey: the winding-one vacuum;  solid and dashed: the two opposite phases of one vibration",
             ha="center", fontsize=7.5, color=MUTED)
    fig.subplots_adjust(wspace=0.05, hspace=0.12, left=0.13)
    save(fig, "fig1-six-shapes")


# ---------------------------------------------------------------- Figure 2: the landscape and the path
def fig_landscape():
    lam = np.linspace(-0.22, 1.22, 600)
    V = (1 + 2 / T) * (lam - lam ** 2) ** 2 / 2          # g^2 V along the Maurer-Cartan line
    CS = 3 * lam ** 2 - 2 * lam ** 3
    fig = plt.figure(figsize=(6.6, 4.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1], hspace=0.18, wspace=0.32)
    a1 = fig.add_subplot(gs[0, 0]); a2 = fig.add_subplot(gs[1, 0], sharex=a1); a3 = fig.add_subplot(gs[:, 1])
    a1.plot(lam, V, color=INK, lw=1.4)
    a1.set_ylabel(r"$g^2\,V$ on the line")
    a2.plot(lam, CS, color=INK, lw=1.4)
    a2.set_ylabel(r"Chern–Simons number")
    a2.set_xlabel(r"$\lambda$  (field $= \lambda\, q_{\rm MC}$)")
    for ax in (a1, a2):
        ax.grid(False)
        for x in (0, 0.5, 1):
            ax.axvline(x, color=RULE, lw=0.8, zorder=0)
    a2.set_xticks([0, 0.5, 1])
    a2.set_xticklabels(["0\nwinding 0", "1/2\nbarrier max.\non the line", "1\nwinding 1"], fontsize=7.5)
    a1.set_ylim(-0.006, 0.068); a1.set_yticks([0, 0.025, 0.05])
    plt.setp(a1.get_xticklabels(), visible=False)
    a1.set_title("(a), (b)  along the straight Maurer–Cartan line", loc="left", color=INK)
    # (c) the plane diag(x, y, y) in p = gq, drawn in (x, sqrt2 y) so the metric dx^2 + 2dy^2 is Euclidean
    xs = np.linspace(-0.25, 0.95, 300); ys = np.linspace(-0.25, 1.35, 300)
    X, Y = np.meshgrid(xs, ys)
    Wp = 0.5 * (OMEGA[0] * X ** 2 + 2 * OMEGA[1] * Y ** 2) - X * Y ** 2
    a3.contour(X, math.sqrt(2) * Y, Wp, levels=np.linspace(-0.2, 0.5, 15), colors=RULE, linewidths=0.45)
    pmc = np.array([U, 1.0])
    a3.plot([0, pmc[0]], [0, math.sqrt(2) * pmc[1]], color=MUTED, lw=1.0, ls="--")
    a3.text(0.33, 0.50, "straight line", fontsize=7.5, color=MUTED, rotation=68, ha="left", va="center")
    # downhill direction of W at p_MC in this plane (metric G = diag(1, 2))
    Hp = np.array([[OMEGA[0], -2 * pmc[1]], [-2 * pmc[1], 2 * OMEGA[1] - 2 * pmc[0]]])
    Gm = np.diag([1.0, 2.0])
    w, V2 = np.linalg.eig(np.linalg.solve(Gm, Hp))
    v = np.real(V2[:, int(np.argmin(np.real(w)))]); v = v / math.sqrt(v @ Gm @ v)
    if v[1] > 0: v = -v
    # gradient flow of W in the metric G (downhill), started off the saddle
    p = pmc + 1e-4 * v; path = [p.copy()]
    for _ in range(400000):                               # explicit Euler on the metric gradient flow, small step
        grad = np.array([OMEGA[0] * p[0] - p[1] ** 2, 2 * OMEGA[1] * p[1] - 2 * p[0] * p[1]])
        p = p - 1e-4 * np.linalg.solve(Gm, grad)
        path.append(p.copy())
        if p @ p < 1e-5: break
    path = np.array(path); DATA["path"] = path
    a3.plot(path[:, 0], math.sqrt(2) * path[:, 1], color=COMP, lw=1.8)
    a3.annotate("", xy=(pmc[0] + 0.16 * v[0], math.sqrt(2) * (pmc[1] + 0.16 * v[1])),
                xytext=(pmc[0], math.sqrt(2) * pmc[1]), arrowprops=dict(arrowstyle="-|>", color=COMP, lw=1.2))
    k = int(np.argmin(np.abs(np.sqrt(2) * path[:, 1] - 0.85)))
    a3.text(-0.18, 1.0, "gradient line\n(blue): action\nexactly $1/(2\\sqrt{t})$",
            fontsize=7.5, color=INK, va="center", ha="left", bbox=dict(fc="white", ec="none", pad=0.8))
    a3.plot([0], [0], "o", color=INK, ms=4); a3.text(0.02, -0.12, "zero field", fontsize=7.5, color=MUTED)
    a3.plot([pmc[0]], [math.sqrt(2) * pmc[1]], "o", color=INK, ms=4)
    a3.text(pmc[0] - 0.04, math.sqrt(2) * pmc[1] + 0.08, "winding-one vacuum", fontsize=7.5, color=MUTED, ha="right")
    a3.text(pmc[0] + 0.06, math.sqrt(2) * pmc[1] - 0.10, "competitor:\nfirst step\ndownhill", fontsize=7.5, color=INK, va="top")
    a3.set_xlabel(r"$x$"); a3.set_ylabel(r"$\sqrt{2}\,y$")
    a3.set_title("(c)  the plane diag$(x,y,y)$, $p=gq$", loc="left", color=INK)
    a3.set_aspect("equal"); a3.set_xlim(-0.2, 1.02); a3.set_ylim(-0.25, 1.75)
    save(fig, "fig2-landscape")


# ---------------------------------------------------------------- Figure 3: the switch
def harmonic(s, t=T):
    a = s * (t + 2); b = -math.sqrt(2) * s * (math.sqrt(t) + 2 * (1 - s) / math.sqrt(t)); c = 2 * s * s
    w2 = np.linalg.eigvalsh(np.array([[a, b], [b, c]]))
    return math.sqrt(w2[0]), math.sqrt(2 * s * (1 + 2 / t - s))


S0 = (T + 2) * (math.sqrt(T + 8) - math.sqrt(T)) / (4 * math.sqrt(T))     # the harmonic switch s_0^*(t)
REGISTERED = (("0.03", 1.1674), ("0.05", 1.1809), ("0.07", 1.1931))       # registered O(g^2) predictions (data table only)


def fig_switch():
    s = np.linspace(1.0, 1.24, 400)
    wc, wh = np.array([harmonic(x) for x in s]).T
    w0 = harmonic(S0)[0]
    fig, ax = plt.subplots(figsize=(5.4, 3.1))
    ax.grid(False)
    ax.axvspan(1.0, S0, color=COMP, alpha=0.06, lw=0, zorder=0)
    ax.axvspan(S0, 1.24, color=HEL, alpha=0.06, lw=0, zorder=0)
    ax.plot(s, wc, color=COMP, lw=1.9, zorder=3)
    ax.plot(s, wh, color=HEL, lw=1.9, ls=(0, (5, 2)), zorder=3)
    # direct labels at the right-hand line ends
    ax.text(1.243, wc[-1], "competitor\n$\\omega_C(s)$, charge 0", color=INK, fontsize=8, va="center", ha="left")
    ax.text(1.243, wh[-1], "Helike\n$\\omega_H(s)$, charge $\\pm2$", color=INK, fontsize=8, va="center", ha="left")
    # the crossing: the one thing to look at
    ax.plot([S0, S0], [0.74, w0], color=INK, lw=0.7, ls=(0, (2, 2)), zorder=2)
    ax.plot([S0], [w0], "o", color=INK, ms=6.5, zorder=5, mec="white", mew=1.2)
    ax.annotate(f"the switch\n$s_0^*={S0:.4f}$", xy=(S0, w0), xytext=(S0 - 0.012, w0 + 0.085), ha="right",
                fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=0.6, shrinkA=0, shrinkB=4))
    ax.text(1.004, 0.755, "competitor lowest", fontsize=7.5, color=MUTED, va="bottom")
    ax.text(1.236, 0.755, "Helike lowest", fontsize=7.5, color=MUTED, va="bottom", ha="right")
    ax.set_xlabel("source strength $s$  ($s=1$: no sources)")
    ax.set_ylabel("harmonic frequency")
    ax.set_title("$t=3$, harmonic approximation at the sourced background $s\\,q_{\\rm MC}$", loc="left", color=MUTED,
                 fontsize=8)
    ax.set_xlim(1.0, 1.24); ax.set_ylim(0.74, 1.30)
    save(fig, "fig3-switch")


# ---------------------------------------------------------------- Figure 4: rigid twist and soft breath
def fig_origin():
    g2 = np.linspace(0, 0.03, 200)
    fig, ax = plt.subplots(figsize=(5.4, 3.0))
    ax.grid(False)
    ax.plot(g2, np.full_like(g2, W_H), color=HEL, lw=1.9, ls=(0, (5, 2)))
    ax.plot(g2, W_H - (16 / 3) * g2, color=COMP, lw=1.9)
    ax.axhline(W_C, color=MUTED, lw=0.9, ls=":")
    ax.text(0.0298, W_H + 0.008, "Helike's level  $E_{0,\\pm2}-E_{0,0}=2u+O(e^{-c/g^2})$", color=INK, fontsize=8,
            ha="right", va="bottom")
    xb = 0.016
    ax.text(0.0008, 1.025, "breathing level  $E_{2,0}-E_{0,0}=2u-\\frac{16}{3}g^2+O(g^3)$",
            color=INK, fontsize=8, ha="left", va="top")
    ax.text(0.0298, W_C + 0.008, "$E_{1,0}-E_{0,0}\\to\\omega_C$ as $g\\to0$ (the other well)", color=MUTED,
            fontsize=7.5, ha="right", va="bottom")
    ax.set_xlabel("coupling $g^2$")
    ax.set_ylabel("level above the vacuum")
    ax.set_title("$SU(2)$, $t=3$, $s=1$, reduced model; leading terms drawn (valid for small $g$, no explicit range)",
                 loc="left", color=MUTED, fontsize=7.5)
    ax.set_xlim(0, 0.0305); ax.set_ylim(0.74, 1.22)
    save(fig, "fig4-origin")


# ---------------------------------------------------------------- The neutral handoff
def fig_handoff():
    # The two thin curves are local energies, not ordered finite-g eigenvalues.
    eta = np.array([0.0, 1.5])
    fig, ax = plt.subplots(figsize=(5.6, 2.55))
    for x in (0.75, 1, 1.25):
        ax.axvline(x, color=RULE, lw=0.85, ls=":" if x == 1 else "-")
    ax.plot(eta, np.zeros_like(eta), color=INK, lw=1.5)
    ax.plot(eta, 1 - eta, color=COMP, lw=1.75, ls=(0, (5, 2)))
    ax.text(0.10, 0.88, r"winding-one, $e_{\rm w}$", color=INK, fontsize=8, va="bottom")
    ax.text(0.10, 0.065, r"origin, $e_{\rm o}$", color=INK, fontsize=8)
    ax.annotate("leading balance", xy=(1, 0), xytext=(1.125, 0.56),
                fontsize=8, ha="center", va="bottom",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.65, shrinkA=1, shrinkB=2))
    ax.set(xlim=(0, 1.5), ylim=(-0.55, 1.07), xlabel=r"source $\lambda/\lambda_*$",
           ylabel=r"local energy $(e-\sigma)/\omega_C$")
    ax.set_xticks([0, 0.75, 1, 1.25, 1.5], ["0", r"$3/4$", "1", r"$5/4$", r"$3/2$"])
    ax.set_yticks([-0.5, 0, 0.5, 1])
    save(fig, "fig-handoff-energies")

    # Match the repeated sections in Figure 1 and the coordinates of Figure 2(c).
    # The normalized 2-D local Gaussian has mass 1-exp(-r^2) inside its r-ellipse.
    J = np.array([[OMEGA[0], -math.sqrt(2)], [-math.sqrt(2), 0]])
    precision = (np.diag(OMEGA[:2]), (J @ J + 2 * np.eye(2)) / math.sqrt(11))
    points = ((0, 0), (U, math.sqrt(2)))
    angles = np.linspace(0, 2 * np.pi, 240)
    circle = np.stack([np.cos(angles), np.sin(angles)])
    profiles = []
    for centre, matrix in zip(points, precision):
        values, vectors = np.linalg.eigh(matrix)
        ellipse = 0.13 * (vectors @ (circle / np.sqrt(values[:, None])))
        profiles.append([np.asarray(centre)[:, None] + math.sqrt(-math.log1p(-mass)) * ellipse
                         for mass in (0.95, 0.80, 0.50)])
    fields = (
        ("Before", r"$\lambda=3\lambda_*/4$", (0, 1), (r"$W_0\to0$", r"$W_1\to1$")),
        ("At half weight", r"$s=s_{1/2}(g)$", (0.5, 0.5), (r"$W_0=1/2$", "$W_1=1/2$\n$+\\,O(g)$")),
        ("After", r"$\lambda=5\lambda_*/4$", (1, 0), (r"$W_0\to1$", r"$W_1\to0$")),
    )
    fig, axes = plt.subplots(2, 3, figsize=(6.35, 5.1))
    for col, (name, source, weights, values) in enumerate(fields):
        for row, (weight, value) in enumerate(zip(weights, values)):
            ax = axes[row, col]
            ax.plot([0, U], [0, math.sqrt(2)], ls=":", lw=0.9, color=MUTED, zorder=1)
            for centre, rings, w in zip(points, profiles, (1 - weight, weight)):
                for j, (x, y) in enumerate(rings):
                    ax.plot(x, y, color=RULE, lw=0.65, zorder=2)
                    if w > 0:
                        ax.fill(x, y, color=COMP, lw=0, alpha=w * (0.10 + 0.04 * j), zorder=2)
                        ax.plot(x, y, color=COMP, lw=0.7 + 0.65 * w, alpha=0.32 + 0.68 * w, zorder=3)
                ax.plot(*centre, "o", color=INK if w else MUTED, ms=2.6, zorder=4)
            ax.set(xlim=(-0.28, 0.91), ylim=(-0.31, 1.78), xticks=(0, U), yticks=(0, math.sqrt(2)))
            ax.set_aspect("equal", adjustable="box")
            ax.set_xticklabels(["0", r"$1/\sqrt{3}$"] if row == 1 else [])
            ax.set_yticklabels(["0", r"$\sqrt{2}$"] if col == 0 else [])
            ax.tick_params(length=2.6, labelsize=7)
            if col == 0:
                ax.set_ylabel(r"$\sqrt{2}\,y$", labelpad=4)
            if row == 1:
                ax.set_xlabel(r"$x$", labelpad=1)
            if row == 0:
                ax.set_title(f"{name}\n{source}", fontsize=9.5, pad=6)
            ax.text(0.97, 0.05, value, transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.86, pad=0.6))
    fig.text(0.055, 0.71, "ground state", rotation=90, va="center", ha="center", fontsize=9)
    fig.text(0.055, 0.258, "first excited", rotation=90, va="center", ha="center", fontsize=9)
    fig.subplots_adjust(left=0.18, right=0.99, bottom=0.10, top=0.90, wspace=0.18, hspace=0.16)
    save(fig, "fig-neutral-handoff")


# ---------------------------------------------------------------- The fences
def fig_fences():
    rec = json.loads((ROOT / "research/h8-step3-certified-20261128/receipt.json").read_text())
    rows = rec["couplings"]
    registered = list(map(Fraction, ("0.002", "0.004", "0.03", "0.05", "0.07")))
    if not rec["all_certified"] or [Fraction(str(row["g2"])) for row in rows] != registered:
        raise ValueError("The fence chart requires the five registered certificate rows")
    estimates = [row["mu2_certified_upper"] for row in rows]
    if not all(row["K-mu*M_negative_definite"] for row in estimates):
        raise ValueError("A fence ceiling is not certified")
    sigma = 3 * S / 2
    floor = lambda m: sigma + m ** 2 / (4 * T * sigma)
    thresh = 274 / (30 * math.sqrt(3))
    ceiling = float(max(Fraction(row["mu_star_exact"]) for row in estimates))
    m = np.arange(0, 10)
    fig, ax = plt.subplots(figsize=(5.4, 3.2))
    ax.axhline(thresh, color=MUTED, lw=0.9, ls="--")
    ax.text(0.1, thresh + 0.012, r"$274/(30\sqrt{3})=5.2731$, the floor at $|m|=7$", fontsize=7.5, color=MUTED, va="bottom")
    ax.axhline(ceiling, color=COMP, lw=1.7)
    ax.text(0.1, ceiling - 0.015, f"certified ceiling: $E_{{1,0}}<{ceiling:.5f}$\n(the second charge-0 eigenvalue)",
            fontsize=8, color=INK, va="top")
    mm = np.linspace(0, 9.4, 300)
    ax.plot(mm, floor(mm), color=INK, lw=1.0)
    open_m = m[(m >= 1) & (m <= 6)]; excl = m[m >= 7]
    ax.plot(open_m, floor(open_m), "o", mfc="white", mec=INK, mew=1.1, ms=6, zorder=4)
    ax.plot(excl, floor(excl), "o", color=INK, ms=6, zorder=4)
    ax.plot([0], [floor(0)], "s", color=MUTED, ms=4.5, zorder=4)
    ax.text(0.25, floor(0) - 0.02, "vacuum floor $\\sigma=nS/2$", fontsize=7.5, color=MUTED, va="top")
    ax.text(4.3, floor(4.3) - 0.07, "charge barrier $\\sigma + m^2/(4t\\sigma)$", fontsize=8, color=INK)
    ax.text(9.4, 4.27, "open: $|m|=1$–$6$, the barrier is below the ceiling,\nso certified floors are still needed (Step 4)", fontsize=7.3, color=MUTED, ha="right", va="bottom")
    ax.text(7.3, floor(7.6) + 0.06, "filled: $|m|\\geq7$,\nexcluded", fontsize=8, color=INK, ha="right")
    ax.set_xlabel("circle charge $|m|$")
    ax.set_ylabel("energy (reduced model)")
    ax.set_title("$t=3$, $s=1$, at each of the five registered couplings", loc="left", color=MUTED, fontsize=8)
    ax.set_xlim(-0.3, 9.5); ax.set_ylim(4.22, 6.0)
    ax.set_xticks(range(0, 10))
    save(fig, "fig5-fences")


# ---------------------------------------------------------------- Appendix D: the data behind every figure
DATA = {}
REG_SRC = "docs/research/helike-flux-background-registration-2026-11-24.md"


def tex_table(label, caption, cols, head, rows):
    out = ["\\begin{table}[h]", "\\centering\\small", f"\\caption{{{caption}}}", f"\\label{{{label}}}",
           f"\\begin{{tabular}}{{{cols}}}", "\\toprule", " & ".join(head) + " \\\\", "\\midrule"]
    out += [" & ".join(r) + " \\\\" for r in rows]
    out += ["\\bottomrule", "\\end{tabular}", "\\end{table}", ""]
    return "\n".join(out)


def write_figure_data():
    """Write sections/appE-figure-values.tex: for every figure, the formula or file each plotted quantity comes from and
    the plotted values at representative points. Generated by this script, so the tables and figures cannot drift."""
    f = lambda x, n=4: f"${x:.{n}f}$"
    sci = lambda x: "$%s\\times10^{%d}$" % tuple(f"{x:.0e}".split("e")[0:1] + [int(f"{x:.0e}".split("e")[1])])
    L = ["% generated by make_figures.py -- do not edit by hand; input at the end of appE-figure-sources.tex",
         "\\subsection*{Plotted values}",
         "The tables below give the drawn quantities at representative points, so a reader can check a curve without "
         "reading it off the plot. \\texttt{make\\_figures.py} writes them in the same run as the figures, so the two "
         "cannot drift apart. Figure~\\ref{fig:six-shapes} draws the frequencies of Table~\\ref{tab:six}, the "
         "handoff figures draw Table~\\ref{tab:handoff-inputs}, and the per-coupling ceilings are in "
         "Table~\\ref{tab:fences-ceiling}; they are not repeated here. Decimals are rounded to the digits shown.", ""]
    # Figure 2
    vline = lambda l: (1 + 2 / T) * (l - l ** 2) ** 2 / 2
    cs = lambda l: 3 * l ** 2 - 2 * l ** 3
    rows = [[f(l, 2), f(vline(l), 5), f(cs(l), 3)] for l in (-0.2, 0, 0.25, 0.5, 0.75, 1.0, 1.2)]
    path = DATA["path"]
    Wp = lambda x, y: 0.5 * (OMEGA[0] * x ** 2 + 2 * OMEGA[1] * y ** 2) - x * y ** 2
    act = Wp(U, 1.0) - Wp(0, 0)
    L.append(tex_table("tab:data-fig2",
        "Data for Figure~\\ref{fig:landscape}. Panels (a), (b): $g^2V(\\lambda\\qmc)=\\tfrac12(1+2/t)(\\lambda-"
        "\\lambda^2)^2$ and $\\CS=3\\lambda^2-2\\lambda^3$ (Proposition~\\ref{prop:mcline}). Panel (c): level sets of "
        "$W=\\tfrac12(\\sqrt t\\,x^2+2u\\,y^2)-xy^2$ on $\\operatorname{diag}(x,y,y)$; the gradient line is the "
        "metric gradient flow of $W$ (metric $dx^2+2\\,dy^2$), integrated by explicit Euler with step $10^{-4}$ from "
        f"$10^{{-4}}$ off the vacuum along the competitor, {len(path) - 1} steps, ending at distance "
        f"{sci(np.hypot(path[-1, 0], math.sqrt(2) * path[-1, 1]))} from zero field. Its action is the drop in $W$, "
        f"$W(\\pmc)-W(0)=1/(2\\sqrt t)={act:.5f}$ (Theorem~\\ref{{thm:path-action}}).",
        "rrr", ["$\\lambda$", "$g^2V$ on the line", "$\\CS$"], rows))
    # Figure 3
    pts = sorted(set([1.0, 1.04, 1.08, 1.12, S0, 1.15, 1.16, 1.20, 1.24]))
    rows = []
    for x in pts:
        wc, wh = harmonic(x)
        tag = " (switch)" if x == S0 else (" (controls)" if abs(x - 1.15) < 1e-12 else "")
        rows.append([f(x, 4) + tag, f(wc), f(wh), f"${wc - wh:+.4f}$"])
    h = 1e-6
    slope = ((harmonic(S0 + h)[0] - harmonic(S0 + h)[1]) - (harmonic(S0 - h)[0] - harmonic(S0 - h)[1])) / (2 * h)
    L.append(tex_table("tab:data-fig3",
        "Data for Figure~\\ref{fig:switch}. $\\wH(s)^2=2s(1+2/t-s)$ and $\\wC(s)^2$ is the smaller eigenvalue of the "
        "charge-0 block $M_s$ of \\eqref{eq:switch-Ms}; see \\eqref{eq:switch-wH}. They cross at "
        "$s_0^*=(t+2)(\\sqrt{t+8}-\\sqrt t)/(4\\sqrt t)$ with $d(\\wC-\\wH)/ds=" + f"{slope:.3f}" + "$ there. Not drawn: the "
        "registered order-$g^2$ predictions $s^*=" + ", ".join(f"{v}" for _, v in REGISTERED) + "$ at $g^2=" +
        ", ".join(g for g, _ in REGISTERED) + "$ (\\texttt{" + REG_SRC.replace("_", "\\_") + "}), which are "
        "predictions, not observed or certified crossings.",
        "lrrr", ["$s$", "$\\wC(s)$", "$\\wH(s)$", "$\\wC-\\wH$"], rows))
    # Figure 4
    rows = [[f(g, 3), f(W_H), f(W_H - 16 / 3 * g), f(W_C)] for g in (0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03)]
    L.append(tex_table("tab:data-fig4",
        "Data for Figure~\\ref{fig:origin}: the leading terms of Corollary~\\ref{cor:origin-eigen} ($SU(2)$, $s=1$), "
        "with $2u=2/\\sqrt t$ and the slope $-2\\kappa_{\\rm ad}(1+1/t)=-16/3$ of Theorem~\\ref{thm:origin-split}. The "
        "corollary holds for all sufficiently small $g$ with no explicit threshold, so the columns are leading terms, "
        "not certified values at these couplings.",
        "rrrr", ["$g^2$", "Helike $2u$", "breathing $2u-\\tfrac{16}{3}g^2$", "limit $\\wC$"], rows))
    # Figure 5
    sig = 3 * S / 2; U5 = 274 / (30 * math.sqrt(3))
    rows = []
    for m in range(10):
        b = sig + m ** 2 / (4 * T * sig)
        st = "vacuum floor" if m == 0 else ("open (below ceiling)" if b < 5.12221 else "excluded")
        rows.append([str(m), f"${225 + m * m}/(30\\sqrt3)$", f(b), st])
    L.append(tex_table("tab:data-fig5a",
        "Data for Figure~\\ref{fig:fences}: the charge barrier $\\sigma+m^2/(4t\\sigma)=(225+m^2)/(30\\sqrt3)$ at "
        "$t=3$, $\\sigma=3S/2$ (Theorem~\\ref{thm:fences-barrier}), compared with the certified ceiling $5.12221$ of Table~\\ref{tab:fences-ceiling}.",
        "rlrl", ["$|m|$", "barrier (exact)", "decimal", "status"], rows))
    L.append("\\clearpage")
    ledger = HERE / "sections" / "appE-figure-values.tex"
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    fig_six_shapes(); fig_landscape(); fig_switch(); fig_origin(); fig_handoff(); fig_fences(); write_figure_data()
    print("eigenvalues of Hess W at q_MC:", np.round(np.sort(ev), 5))
    print("written:", sorted(p.name for p in OUT.iterdir()))
