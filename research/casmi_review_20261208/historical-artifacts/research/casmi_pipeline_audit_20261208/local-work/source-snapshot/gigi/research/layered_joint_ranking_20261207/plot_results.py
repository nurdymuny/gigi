"""Static scientific figure from audited aggregate ranking receipts only."""
from pathlib import Path
import json
import hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    source = HERE / 'evidence/ranking-results.json'
    results = json.loads(source.read_text())
    audit = json.loads((HERE / 'evidence/ranking-audit.json').read_text())
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert audit['pass_all'] and audit['results_sha256'] == digest
    references = [('common_rich', 'Common rich baseline (primary)'),
                  ('greedy_joint', 'Greedy, same joint evidence'),
                  ('milp_joint', 'MILP, same joint evidence'),
                  ('separable', 'Cross-spectrum relationships removed'),
                  ('unlinked', 'All relationships removed')]
    mean = np.array([results['mrr']['voracity_joint'] - results['mrr'][key]
                     for key, _ in references])
    intervals = np.array([results['comparisons']['voracity_joint_minus_' + key]['interval']
                          for key, _ in references])
    y = np.arange(len(references))[::-1]
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                         'axes.spines.top': False, 'axes.spines.right': False,
                         'axes.spines.left': False, 'svg.fonttype': 'none'})
    fig, ax = plt.subplots(figsize=(12, 5.7), dpi=160)
    fig.subplots_adjust(left=.36, right=.95, top=.77, bottom=.23)
    ax.axvline(0, color='#5c6770', lw=1, ls='--', zorder=0)
    for i, yi in enumerate(y):
        ax.plot(intervals[i], [yi, yi], color='#236c85', lw=2.3, solid_capstyle='round')
        ax.scatter(mean[i], yi, s=48, color='#123d50', zorder=3)
    ax.set_yticks(y, [label for _, label in references])
    ax.tick_params(axis='y', length=0, pad=12)
    ax.set_ylim(-.6, len(references)-.4)
    ax.set_xlabel('Voracity MRR@25 minus comparator MRR@25', labelpad=12)
    ax.grid(axis='x', color='#e3e8ec', linewidth=.7)
    ax.set_axisbelow(True)
    fig.text(.04, .94, 'Does full-layer joint assignment improve molecule ranking?',
             fontsize=17, weight='bold', color='#143747', va='top')
    fig.text(.04, .875, 'Dots: mean paired differences. Lines: descriptive 95% bootstrap intervals.',
             fontsize=11, color='#465963')
    fig.text(.04, .11, f"1,280 previously opened development molecules; added joint score available for "
             f"{results['joint_available_queries']}.\n"
             'Same baseline, candidates and folds. Fresh holdout sealed. These are not Kaggle scores.',
             fontsize=10, color='#465963', va='top', linespacing=1.6)
    outputs = []
    for ext in ('png', 'svg', 'pdf'):
        path = HERE / ('ranking-comparisons.' + ext)
        fig.savefig(path, facecolor='white')
        outputs.append(path)
    plt.close(fig)
    record = dict(results_sha256=digest, matplotlib_version=matplotlib.__version__,
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  outputs={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs})
    (HERE / 'evidence/figure-manifest.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
