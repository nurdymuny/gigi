"""Render the audited silhouette path using source pixels and measured CSVs."""
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle
import numpy as np

from audit import ROOT, segment, video

BLUE, GREEN, ORANGE, INK = '#214b73', '#16715e', '#a45621', '#232b35'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.spines.top': False,
                     'axes.spines.right': False, 'text.color': INK, 'axes.labelcolor': INK,
                     'axes.titleweight': 'normal', 'savefig.facecolor': 'white'})


def load(run):
    return np.genfromtxt(ROOT/f'measured-{run}.csv', names=True, delimiter=',')


def arrow_values(m, k):
    th = np.deg2rad(m['axis_deg_lift'][k])
    return m['center_x_px'][k], -m['center_y_up_px'][k], 36*np.cos(th), -36*np.sin(th)


def camera(ax, frames, m, k, label):
    ax.imshow(frames[k], cmap='gray', vmin=0, vmax=220)
    ax.contour(segment(frames[k], 100), levels=[.5], colors=['#a1ebce'], linewidths=.65)
    x, y, dx, dy = arrow_values(m, k)
    ax.annotate('', (x+dx, y+dy), (x, y), arrowprops={'arrowstyle': '-|>', 'color': '#ffbd62', 'lw': 2.4})
    ax.set_title(label, fontsize=10, loc='left')
    ax.set_axis_off()


def shape_axes(ax):
    ax.axhline(0, color='.84', linewidth=.8)
    ax.axvline(0, color='.84', linewidth=.8)
    ax.scatter([0], [0], color=INK, marker='+', s=52, zorder=4)
    ax.set(xlim=(-.6,.6), ylim=(-.6,.6), xlabel='Diagonal contrast', ylabel='Off-axis contrast')
    ax.set_aspect('equal')


def main():
    runs = json.loads((ROOT/'results.json').read_text(encoding='utf-8'))
    m = load(1)
    frames, _ = video(1)
    r = runs[0]
    a, b, c = [r['candidates'][0]['start_frame'], r['candidates'][0]['end_frame'], r['candidates'][1]['end_frame']]
    assert r['first_double']['winding'] == -2 and not r['first_double']['reverses']
    lo, hi = round(a), round(c)
    w = m['w_real']+1j*m['w_imag']
    f = m['frame']
    phase = m['axis_deg_lift']-np.interp(a, f, m['axis_deg_lift'])

    fig = plt.figure(figsize=(12.2,7.8), layout='constrained')
    fig.suptitle('The silhouette comes back before its arrow does', fontsize=22, x=.02, ha='left')
    grid = fig.add_gridspec(3, 6, height_ratios=[1, 1.6, .12])
    chosen = [round(a), round((a+b)/2), round(b), round((b+c)/2), round(c)]
    for j, (n, desc) in enumerate(zip(chosen, ['Start','Halfway','First return','Halfway','Second return'])):
        camera(fig.add_subplot(grid[0, j]), frames, m, n, f'{desc}  /  frame {n}')
    legend = fig.add_subplot(grid[0, 5]); legend.axis('off')
    legend.text(.02, .5, 'Raw top-view frames\nMint: extracted contour\nGold: tracked major axis\n\nThe arrow is computed,\nnot a physical marker.', fontsize=10, va='center', linespacing=1.6)
    ax = fig.add_subplot(grid[1, :3]); shape_axes(ax)
    ax.add_patch(Circle((0, 0), .02, color=ORANGE, alpha=.16, zorder=1))
    loc = np.arange(int(np.ceil(a)), int(np.floor(b))+1)
    start, end = np.interp([a,b], f, w.real)
    polygon = np.r_[start, w[loc], end]
    ax.plot(polygon.real, polygon.imag, color=BLUE, lw=1.6)
    ax.plot([start,end], [0,0], color=ORANGE, lw=2, marker='|', zorder=5)
    ax.scatter(w[loc].real, w[loc].imag, c=loc, cmap='viridis', s=11, zorder=3)
    ax.annotate('clockwise', xy=(w[28].real, w[28].imag), xytext=(.15,-.32), color=BLUE,
                arrowprops={'arrowstyle': '->', 'color': BLUE}, fontsize=9)
    ax.annotate('Round section', (.01,.01), (.13,.12), arrowprops={'arrowstyle': '->', 'color': INK}, fontsize=9)
    ax.set_title('One loop in measured shape space', loc='left', fontsize=13)
    ax = fig.add_subplot(grid[1, 3:])
    ix = slice(lo, hi+1)
    ax.plot(f[ix], phase[ix], color=BLUE, lw=2)
    for n, angle, label in [(a,0,'Start'),(b,-180,'Arrow reversed'),(c,-360,'Arrow restored')]:
        ax.axvline(n, color='.76', linestyle=':', zorder=0)
        ax.scatter([n], [angle], color=ORANGE, marker='o', zorder=3)
        ax.annotate(label, (n, angle), xytext=(6, 7) if n != c else (-8, 24), textcoords='offset points',
                    fontsize=9, ha='left' if n != c else 'right')
    ax.set(xlabel='Native video frame (0-based)', ylabel='Continuous axis turn (degrees)', yticks=[-360,-270,-180,-90,0],
           xlim=(lo-3,hi+3), ylim=(-389,32))
    ax.grid(axis='y', color='.91'); ax.set_title('The lifted arrow remembers both turns', loc='left', fontsize=13)
    note = fig.add_subplot(grid[2, :]); note.axis('off')
    note.text(0,.38,'Run 1, Di Giusto, Bergougnoux & Guazzelli (2025), CC BY 4.0. Dots are recorded frames; the audit closes the measured path along the horizontal ray.', fontsize=9)
    fig.savefig(ROOT/'shape-loop.png', dpi=170); plt.close(fig)

    fig, axes = plt.subplots(3, 2, figsize=(12,8.7), layout='constrained', sharey='row')
    fig.suptitle('What changes during a turn?', fontsize=21, x=.02, ha='left')
    for col, run in enumerate((1,4)):
        data = load(run)
        f = data['frame']
        z = data['w_real']+1j*data['w_imag']
        valid = np.isfinite(z)
        ax = axes[0,col]
        ax.fill_between(f, abs(z)-data['threshold_spread'], abs(z)+data['threshold_spread'], color=GREEN, alpha=.22,
                        label='Threshold spread')
        ax.plot(f, abs(z), color=GREEN, lw=1.35)
        ax.axhline(.02, color=ORANGE, linestyle=':', label='Roundness margin')
        ax.set(ylim=(0,.6)); ax.set_title(f'Run {run}  /  {valid.sum()} measured frames', loc='left', fontsize=13)
        if col == 0: ax.legend(loc='lower right', frameon=False, fontsize=8)
        ax = axes[1,col]
        turn = np.rad2deg(np.angle(z[:-1].conj()*z[1:]))/2
        ax.plot(f[1:], turn, color=BLUE, lw=.8)
        ax.axhline(0, color='.75', lw=.65)
        if col == 0: ax.set_ylabel('Axis advance (degrees/frame)')
        ax = axes[2,col]
        for step, color in [(4, BLUE), (8, GREEN), (16, ORANGE)]:
            ax.plot(f, data[f'curvature_{step}'], color=color, lw=.9, alpha=.76, label=f'{step}-frame stride')
        ax.axhline(0, color='.75', lw=.65); ax.set_xlabel('Native video frame')
        if col == 0: ax.legend(loc='upper right', frameon=False, fontsize=8)
        for ax in axes[:,col]: ax.grid(axis='y', color='.93'); ax.margins(x=.015)
    axes[0,0].set_ylabel('Shape elongation (relative eigengap)')
    axes[2,0].set_ylabel('Signed curvature in shape space')
    fig.savefig(ROOT/'motion-and-curvature.png', dpi=160); plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(7.1,3.6), layout='constrained')
    fig.suptitle('Follow two returns  /  run 1', fontsize=15)
    a0, a1 = axes
    shape_axes(a1)
    im = a0.imshow(frames[lo], cmap='gray', vmin=0, vmax=220); a0.set_axis_off()
    arrow = a0.annotate('', (1,1), (0,0), arrowprops={'arrowstyle':'-|>', 'color':'#ffbd62', 'lw':2.5})
    title = a0.set_title('', loc='left', fontsize=9)
    history, = a1.plot([], [], color=BLUE, lw=1.3)
    marker, = a1.plot([], [], 'o', color=ORANGE, markersize=5)
    a1.set_title('Computed shape trace', fontsize=10)

    def animate(k):
        im.set_data(frames[k]); x,y,dx,dy = arrow_values(m,k)
        arrow.xy = (x+dx,y+dy); arrow.set_position((x,y))
        title.set_text(f'Frame {k}  /  axis turn {phase[k]:+.0f} degrees')
        history.set_data(w[lo:k+1].real,w[lo:k+1].imag)
        marker.set_data([w[k].real],[w[k].imag])
        return im, arrow, title, history, marker

    seq = [lo]*7 + list(range(lo,hi+1)) + [hi]*10
    FuncAnimation(fig, animate, frames=seq, blit=False).save(ROOT/'two-returns.gif', writer=PillowWriter(fps=10), dpi=105)
    plt.close(fig)


if __name__ == '__main__':
    main()
