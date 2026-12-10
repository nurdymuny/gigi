"""Assumption-based MRR sensitivity model. Reads no spectra, labels, or scores.

True candidate score = t*Z0; each of N-1 wrong scores = a+t*Zj.
Smaller is better. Z are iid standard normal before sharing Z0 in comparisons.
The common true-score noise makes wrong-beats-true events dependent marginally.
Coverage is stipulated, not estimated. This is not a Kaggle forecast.
"""
import argparse
import csv
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.stats import binom


def conditional_rr(n_wrong, p_wrong_beats_true, cutoff=25):
    if n_wrong < 0 or cutoff < 1 or not 0 <= p_wrong_beats_true <= 1:
        raise ValueError('nonnegative count, positive cutoff and probability required')
    j = np.arange(min(n_wrong, cutoff-1)+1)
    return float(np.sum(np.exp(binom.logpmf(j, n_wrong, p_wrong_beats_true))/(j+1)))


def expected_mrr(n_candidates=100, separation=2., noise_scale=1., coverage=.9, cutoff=25):
    if n_candidates < 1 or noise_scale <= 0 or not 0 <= coverage <= 1:
        raise ValueError('positive candidate count/noise and valid coverage required')
    def integrand(z):
        p = float(ndtr(z-separation/noise_scale))
        return math.exp(-z*z/2)/math.sqrt(2*math.pi)*conditional_rr(n_candidates-1,p,cutoff)
    value, error = quad(integrand, -12., 12., epsabs=2e-11, epsrel=2e-11, limit=200)
    if error > 1e-8:
        raise ArithmeticError('quadrature did not meet declared tolerance')
    return coverage*value


def effective_noise(channels, correlation, per_channel_scale=1.):
    if channels < 1 or not 0 <= correlation <= 1 or per_channel_scale <= 0:
        raise ValueError('positive count/scale and correlation in [0,1] required')
    return per_channel_scale*math.sqrt((1+(channels-1)*correlation)/channels)


def scenario_rows():
    baseline = expected_mrr()
    rows = []
    for channels, corr in [(1, 1.), (3, 1.), (3, .9), (3, .5), (3, 0.)]:
        for scale in [1., .9, .8]:
            t = effective_noise(channels, corr, scale)
            mrr = expected_mrr(noise_scale=t)
            rows.append(dict(channels=channels, error_correlation=corr,
                             per_channel_score_error_sd_scale=scale, effective_sd_scale=t,
                             conditional_pairwise_accuracy=float(ndtr(2./(math.sqrt(2)*t))),
                             assumed_mrr=mrr, lift_from_stipulated_baseline=mrr-baseline))
    return rows


def write_artifacts(destination):
    destination = Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    rows = scenario_rows()
    receipt = dict(kind='mathematical_sensitivity_not_empirical_forecast',
                   assumptions=dict(candidates=100,coverage=.9,separation=2.,cutoff=25,
                       model='iid Gaussian candidate score errors; equal positive wrong-candidate mean gaps',
                       spectral_link='score-error SD is assumed proportional to spectral prediction RMSE; unmeasured'),
                   baseline_mrr=expected_mrr(),rows=rows,
                   candidate_burden=[dict(candidates=n,baseline=expected_mrr(n_candidates=n),
                       sd_reduced_20_percent=expected_mrr(n_candidates=n,noise_scale=.8)) for n in [25,100,500]],
                   empirical_data_read=False,holdout_opened=False)
    (destination/'scenarios.json').write_text(json.dumps(receipt,indent=2)+'\n')
    with (destination/'scenarios.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10,4.3),layout='constrained')
    scales=np.linspace(.6,1.,25)
    for k,rho,label in [(1,1.,'One channel'),(3,.9,'Three channels: correlation 0.9'),
                        (3,.5,'Three channels: correlation 0.5'),(3,0.,'Three channels: correlation 0')]:
        values=[expected_mrr(noise_scale=effective_noise(k,rho,t)) for t in scales]
        axes[0].plot((1-scales)*100,values,label=label)
    axes[0].set(xlabel='Assumed score-error SD reduction per channel (%)',ylabel='Expected MRR@25',ylim=(0,1))
    axes[0].legend(fontsize=7,loc='lower right')
    for n in [25,100,500]:
        axes[1].plot((1-scales)*100,[expected_mrr(n_candidates=n,noise_scale=t) for t in scales],label=f'{n} candidates')
    axes[1].set(xlabel='Assumed score-error SD reduction (%)',ylabel='Expected MRR@25',ylim=(0,1))
    axes[1].legend(fontsize=8)
    for ax in axes:
        ax.grid(alpha=.2);ax.set_xlim(0,40)
    fig.suptitle('Assumption-based sensitivity — not a Kaggle score forecast',fontsize=13)
    fig.supxlabel('Coverage = 0.90; positive mean gap = 2 initial score-error SDs; Gaussian errors.',fontsize=9)
    fig.savefig(destination/'lift-sensitivity.png',dpi=160)
    fig.savefig(destination/'lift-sensitivity.pdf')
    plt.close(fig)
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',required=True)
    write_artifacts(parser.parse_args().out)
