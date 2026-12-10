# Better evidence for the geometry: a multi-pipeline strategy and a mathematical lift model

Bee Rosa Davis · 10 December 2026 · Research note and proposed design

**Status:** strategy and assumption-based calculations, not a new molecular-ranking result. The calculations below read no spectra, query labels or held-out scores. M5 version 2 has passed private Windows/Kaggle output parity and has been submitted as **59666035**. Its score was pending when this model was specified. The remaining 2,048-molecule validation set stays sealed.

## What I want to keep, and what I want to add

I do not want to go back to burying the geometry inside a small correction to somebody else's answer. I also do not want to confuse a geometrically clean comparison with a complete account of the chemistry. Both things can be true: the distance can be computed correctly, and the object I give it can still be incomplete.

The question is no longer whether I should attach more pipelines because other people have more pipelines. It is whether those pipelines supply evidence that my representation currently lacks: a candidate that never reached the list, a fragment whose formation depends on collision energy, or a measured reference spectrum that distinguishes two otherwise similar structures.

My proposal has three parts: improve the candidate's predicted spectral object, compare it to the observation condition by condition, and combine that geometric evidence with independently useful recognition and reference evidence. I want each contribution visible, removable and scored on its own. If removing the geometry changes no useful decision, I have not demonstrated its value, however sophisticated the implementation looks.

## 1. What the existing record actually establishes

| Evidence | What it establishes | What it does not establish |
|---|---|---|
| H3 confirmation: 4,096 molecules; M0 0.490569 to M5 0.625905; paired lower bound +0.126317 | Formation-weighted fragments improved this registered local comparison | The gain over FPNet, a Kaggle score, or an improvement from structural transport |
| Private M5 v2: 400 demonstration molecules, 57,962 candidate entries; nine B0 fallbacks | Execution, candidate alignment and exact exported CSV parity across Windows/Kaggle | Accuracy on hidden competition molecules |
| Raw distance difference at most 7.994e-15 | Numerical agreement within the declared tolerance | Bit-identical internal computation; B0 raw scores differed by up to 1.0431e-4 |
| Prior B0 public score: 0.295 | One actual competition result | A calibration point sufficient to identify a new method's expected score |

Sources: [confirmation receipt](../../research/geometric_ranker_20261208/confirm-holdout-result.json), [confirmation interpretation](geometric-ranker-20261208/RESULT-HOLDOUT-CONFIRMATION.md), [private-run receipt](../../research/geometric_ranker_20261208/m5-kaggle-v2-verification.json), and [numerical tie policy](../../research/geometric_ranker_20261208/M5_NUMERICAL_TIES.md).

The confirmed 4,096-molecule test has already been opened. I will not relabel it a fresh test for the proposed ensemble. The untouched validation reservation is a separate object.

Two public notebooks inspected on 10 December describe much larger systems: expanded candidate stores, library matching, learned spectrum–structure models, forward fragmentation and guarded rank fusion. One reports a public score of 0.532. Those are public authors' reports and source descriptions, not results I reproduced. Their private validation, every embedded dependency and prize eligibility have not been audited here. They suggest possible evidence channels, not a proven recipe to copy indiscriminately. [0.532 reproduction notebook](https://www.kaggle.com/code/cosmorin/how-to-reach-silver-casmi26-0-532-reproduction), [six-model fusion notebook](https://www.kaggle.com/code/mizeroluckygall/casmi26-six-model-fusion-neural-rank-1-swap).

## 2. The geometry that is running now

The current M5 score is an exact optimal-transport cost between weighted mass objects. It is **not** the full Gromov–Wasserstein structural arm and does not use the pairwise structural matrix in its score. That distinction matters because the earlier structural hypotheses were not supported.

For the observation, write a finite probability measure

$$\mu_q=\sum_i a_i\delta_{x_i}.$$

The current construction normalizes square-root intensities within each usable spectrum, averages usable spectra, allocates a fixed precursor mass and includes a void point. It pools conditions; it does not preserve an energy-indexed matching problem. For a candidate, mass classes receive weights

$$s_A=\sum_{f:\,A(f)=A}p_\theta(f),\qquad
v_A\propto \max(s_A,10^{-300})^\gamma,\quad\gamma=\tfrac12.$$

The candidate measure $\nu_c=\sum_j b_j\delta_{y_j}$ also includes declared hydrogen shifts, adduct offsets, precursor weight and void weight. The fitted probabilities concern fragment appearance; these normalized weights are **not a validated physical intensity simulator**.

The common ground metric is

$$d(x,y)=\min\{|x-y|/\tau,2\lambda\},\quad
d(x,\varnothing)=\lambda,\quad d(\varnothing,\varnothing)=0,$$

with $\tau=0.01$ Da and $\lambda=1.5$. The raw M5 score is

$$D_G(q,c)=W_1^d(\mu_q,\nu_c)
=\min_{\pi\geq0}\sum_{ij}\pi_{ij}d(x_i,y_j),
\quad\pi\mathbf1=a,\quad\pi^T\mathbf1=b.$$

Smaller is better. The production ranking uses a fixed 12-decimal key, B0 for numerical ties and canonical identity for exact ties. Unsupported observations fall back to B0. This is a specified fallback, not evidence that M5 understood those observations.

Code anchors, pinned at the deployed source revision: [`confirm_h3.score_rec`, especially the exact transport calls](https://github.com/nurdymuny/gigi/blob/0294e886/research/geometric_ranker_20261208/confirm_h3.py#L237); [`spectrum_object`](https://github.com/nurdymuny/gigi/blob/0294e886/research/geometric_ranker_20261208/fgw_arm.py#L45); [`class_weights` and `candidate_weighted`](https://github.com/nurdymuny/gigi/blob/0294e886/research/geometric_ranker_20261208/likely_frag.py#L123); [deployed ranker](../../research/geometric_ranker_20261208/m5_submission.py); [export and raw-score bindings](../../research/geometric_ranker_20261208/run_m5.py).

## 3. Preserve conditions before trying to combine models

Let $e$ identify an observed condition: adduct, polarity, collision energy and instrument when measured. My proposed object is the family $\{\mu_{q,e}\}_{e\in E_q}$, rather than one pooled mass cloud. A conditional candidate predictor produces $\nu_{c,e;\theta}$.

The first extension I would test is deliberately simple:

$$D_{G,\mathrm{cond}}(q,c)=\sum_{e\in E_q}\omega_{q,e}
 W_1^{d_e}(\mu_{q,e},\nu_{c,e;\theta}),\quad
\omega_{q,e}\geq0,\quad\sum_e\omega_{q,e}=1.$$

Every candidate for the same query receives the same condition weights. Missing energy is unknown, not zero energy. Missing spectra are absent, not a perfect match. I will not rotate mass coordinates or optimize away an adduct mismatch as if physical mass were an arbitrary gauge.

On a fixed product space with fixed positive weights and genuine component metrics, this sum is a metric on the measures; its pullback to molecules can be a pseudometric because distinct structures can share an image. Query-dependent missingness, query-dependent weights or candidate-specific feature maps do **not** automatically define a single symmetric metric between molecules. In that case I will call the result a conditional discrepancy and retain only the properties actually proved for it.

Better fragment formation models can enter here without changing the transport solver. For example, a conditional model can estimate $p_\theta(f\mid c,e)$, then use the existing declared mass-class weighting rule. Predicting calibrated intensity distributions is a different hypothesis and needs its own target and controls. I will not silently exchange formation probability, intensity and likelihood.

## 4. Three channels, with a common candidate set

Let

$$\mathcal C_q=\operatorname{canonicalize}\left(
\mathcal C_q^{\rm current}\cup\mathcal C_q^{\rm retrieval}
\cup\mathcal C_q^{\rm additional}\right).$$

Each candidate retains provenance. All methods see this same set in the ranking comparison. Candidate expansion gets a separate comparison because it changes the task difficulty and answer coverage.

The proposed channels are:

| Channel | Evidence | Required check |
|---|---|---|
| G: geometric explanation | Condition-resolved transport to predicted candidate fragments | Preserve physical coordinates, weighting and condition identity |
| N: neural recognition | A public, appropriately licensed spectrum–candidate model | Verify preprocessing, training provenance and out-of-fold behavior |
| L: reference evidence | Direct or related-spectrum library evidence | Canonical identity, spectrum overlap and source-provenance audit |

Each active scoring channel must score the entire common candidate set. If it cannot, its missing candidate scores cannot quietly become zeros or perfect distances. The first design treats that channel as unavailable for the query until a separately specified partial-coverage rule is validated. Expensive union rescoring must fit the notebook budget; candidate caps are frozen without knowing the query answer.

## 5. Two places to combine evidence

**Representation fusion:** multiple predictors can supply candidate fragment measures on the same mass/condition space. A declared mixture

$$\bar\nu_{c,e}=\sum_h\alpha_h\nu^{(h)}_{c,e},\qquad
\alpha_h\geq0,\quad\sum_h\alpha_h=1$$

is still a probability measure, so $W_1(\mu_{q,e},\bar\nu_{c,e})$ remains a genuine transport distance. It is not generally equal to the weighted mean of the individual distances. Mixing poor predictions can blur discriminative peaks. I would compare it with the individual predictors, not assume that averaging helps. A Wasserstein barycenter is another possible object, but introduces an additional optimization problem and is not necessary for this first design.

**Decision fusion:** when channels represent different kinds of evidence, I should not pretend their raw numbers are commensurate. Calibrate a distribution on the shared candidates:

$$p_G(c\mid q)=\frac{\exp[-D_G(q,c)/T_G]}{\sum_{u\in\mathcal C_q}\exp[-D_G(q,u)/T_G]},$$

with analogous calibrated distributions for N and L. A transparent initial combination is

$$p_{\rm mix}(c\mid q)=\sum_{h\in\{G,N,L\}}w_h(q)p_h(c\mid q),\qquad
w_h(q)=\frac{A_h(q)\exp[\beta_h^Tz_q]}{\sum_j A_j(q)\exp[\beta_j^Tz_q]}.$$

$A_h$ is measured availability; $z_q$ contains permitted quality/context variables, not the unknown answer. There must be at least one available channel. A constant-weight mixture is the first baseline; a learned gate earns its complexity only if it improves on it. Temperatures and gates are trained inside development folds. I will not multiply all channels' probabilities as though they were independent: they often reuse the same peaks, candidate database and pretrained encoder.

The mixture is a probabilistic ranking rule, **not** itself a Riemannian distance. G alone remains the geometry-first experiment. The combined system is explicitly a hybrid. I will report its geometric weight, score contribution, correct-rank changes, and the result of removing G. A hard lower bound on G's weight is not a substitute for evidence that G helps.

Cross-fitting is essential here: base predictions for training the combination must come from models that did not fit those molecules. The outer evaluation molecules must also be excluded from all inner calibration and model selection. Pretraining overlaps need their own provenance audit; calling a model frozen does not establish independence. This follows the established stacked-generalization principle, not a new theorem of this project. [Wolpert, 1992](https://machine-learning.martinsewell.com/ensembles/stacking/Wolpert1992.pdf).

## 6. What does “more accurate spectra” mean mathematically?

Adding pipelines does not improve an instrument's measurements. It may improve our predicted spectral distribution or our interpretation of the measured distribution. I need separate quantities:

- Mass calibration error, in Da.
- Error in normalized intensity or fragment weights.
- Spectral discrepancy, such as $W_1^d(\nu_{c,e}^{\rm predicted},\nu_{c,e}^{\rm reference})$.
- Fragment-appearance discrimination or calibration.
- Correct-candidate rank and MRR@25.

There is no universal conversion from a five-point fragment AUC increase, or a ten-percent cosine improvement, into an MRR increase. The geometry supplies a useful stability bound, but the candidate margins determine whether it changes a decision.

For measures on the same metric space, the triangle inequality gives

$$|W_1(\hat\mu,\hat\nu_c)-W_1(\mu,\nu_c)|
\leq W_1(\hat\mu,\mu)+W_1(\hat\nu_c,\nu_c).$$

For fixed condition weights, sum the corresponding bounds over $e$. If every candidate score error is bounded by $\eta_q$, define an ideal true-versus-wrong margin

$$\gamma_{qc}=D(q,c)-D(q,c_*).$$

Then

$$\hat D(q,c)-\hat D(q,c_*)\geq\gamma_{qc}-2\eta_q.$$

Every competitor with $\gamma_{qc}>2\eta_q$ is safely below the truth. If
$U_q(\eta)=\#\{c\ne c_*:\gamma_{qc}\leq2\eta\}$, the observed true rank is at most $1+U_q(\eta)$. Its truncated reciprocal rank is therefore bounded below by $\psi_{25}(1+U_q)$, where $\psi_K(r)=1/r$ for $r\leq K$ and zero otherwise.

This bound is useful but limited. Decreasing $\eta$ improves a conservative certificate; it does not prove that an actual ranking improves. If the idealized chemistry model already assigns a wrong candidate a lower distance, its margin is negative. Reducing numerical or measurement noise will not repair that bias. The Wasserstein metric property is standard; the bound above is its direct application. [Peyré and Cuturi, *Computational Optimal Transport*](https://arxiv.org/abs/1803.00567).

For fixed supports under a bounded ground metric of diameter $B$, a weight-only perturbation also satisfies

$$W_1(\nu,\hat\nu)\leq B\operatorname{TV}(b,\hat b)
=\frac B2\|b-\hat b\|_1.$$

Here $B=3$ for the present ground metric. Transport common mass identically and move the unmatched mass at cost at most $B$ to prove the bound. Support/mass-position errors require an additional transport term. This provides a concrete route from weight prediction error to a score-error bound; it still does not identify the real margin distribution.

## 7. Coverage is a separate factor, not free lift

Let $C$ be the event that the correct identity is in the candidate set. Exactly,

$$\operatorname{MRR@25}=\Pr(C)\,\mathbb E[\psi_{25}(R)\mid C]=c\,m.$$

For an old and new system,

$$\Delta\operatorname{MRR}=m\,\Delta c+c\,\Delta m+\Delta c\,\Delta m.$$

This is accounting, not a causal promise. Adding candidates can increase coverage and decrease conditional ranking quality. With usability $A$, the exact conditional expansion is

$$\operatorname{MRR}=c\{u\,m_{\rm usable}+(1-u)m_{\rm fallback}\},
\qquad u=\Pr(A\mid C).$$

That prevents me from confusing candidate recall, availability and accuracy. Hidden competition candidate recall is unknown without its answers. The 34 missing truths in the separate 4,096-molecule confirmation cannot be substituted for Kaggle recall.

## 8. A pure mathematical model of possible lift

I can calculate a conditional expectation once I state a probabilistic model. I cannot derive our future score from mathematics alone.

For this illustration only, suppose the answer is present, there are $N$ candidates, and lower scores are better:

$$\hat D_*=tZ_0,\qquad \hat D_j=a+tZ_j,\quad j=1,\ldots,N-1,$$

where all $Z$ are independent standard normals, $a>0$ is the common wrong-candidate mean gap in units of the initial score-error standard deviation, and $t$ is the new standard-deviation ratio. These Gaussian variables are a local surrogate for ranking errors, not literal nonnegative transport distances. Equal wrong-candidate gaps and independent candidate errors are simplifying assumptions.

Conditional on $Z_0=z$, a wrong candidate beats the truth with probability

$$p_t(z)=\Phi(z-a/t).$$

Thus $B\mid Z_0=z\sim\mathrm{Binomial}(N-1,p_t(z))$ and $R=1+B$. The expected score with stipulated coverage $c$ is

$$\boxed{M(t)=c\int_{-\infty}^{\infty}\phi(z)
\sum_{b=0}^{\min(N-1,24)}\frac{\binom{N-1}{b}p_t(z)^b[1-p_t(z)]^{N-1-b}}{b+1}\,dz.}$$

The shared $Z_0$ matters. Treating all pairwise errors as independent after integrating out the true score produces the wrong rank distribution. Nor may I replace $\mathbb E[1/R]$ with $1/\mathbb E[R]$.

For unequal gaps and competitor variances, conditional Bernoulli probabilities differ. The coefficient of $u^b$ in

$$\prod_{j=1}^{N-1}\{(1-p_j(z))+p_j(z)u\}$$

gives the Poisson-binomial probability of $b$ competitors outranking the truth. Integrating those coefficients extends the same calculation. Additional dependence between wrong-candidate errors requires a richer joint model; it does not disappear by using this polynomial.

The actual pairwise accuracy in the equal-gap model is $\Phi(a/(\sqrt2t))$. Turning a measured spectral improvement into $t$ needs another assumption. Under a local linear approximation, score-error variance is $g^TVg$, where $g$ is score sensitivity and $V$ is spectral-error covariance. Even reducing the total spectral MSE need not reduce $g^TVg$ if errors move into more discriminative directions. Only if the relevant covariance scales as $V'=t^2V$, with stable sensitivity and bias, does an RMSE ratio $t$ transfer directly to the score model. A 20% RMSE reduction is $t=0.8$, a 36% MSE reduction—not “20 percentage points more accurate.”

## 9. How independent evidence enters that model

For a linear, equally calibrated score-error surrogate, let $\Sigma$ be the covariance of channel errors. A weighted combination has

$$\operatorname{Var}(\varepsilon_w)=w^T\Sigma w,\qquad\mathbf1^Tw=1.$$

With unbiased errors and nonsingular $\Sigma$, the unconstrained minimum-variance weights are

$$w_* = \frac{\Sigma^{-1}\mathbf1}{\mathbf1^T\Sigma^{-1}\mathbf1}.$$

Negative weights can occur. The actual probability-mixture proposal uses nonnegative weights; an unconstrained formula is not a justification to insert negative probabilities. Biased channels add $(w^Tb)^2$ to mean-squared error, and a bad new channel can hurt.

For $H$ equal-variance channels, equal weights and pairwise error correlation $\rho$,

$$t_{\rm eff}=t_{\rm individual}\sqrt{\frac{1+(H-1)\rho}{H}}.$$

This is the precise reason to seek complementary evidence. At $\rho=1$, copies add nothing. At $\rho=0$, three independent estimates reduce the standard deviation by $\sqrt3$. These are correlations of **errors on the same target**, not correlations of arbitrary raw scores. They have not been measured for our proposed channels. The formula is an analytic surrogate, not a theorem that the nonlinear probability mixture achieves this variance.

## 10. The resulting numbers, under explicitly invented assumptions

For the following sensitivity calculation I stipulate $N=100$, $c=0.90$, $a=2$, zero bias and the Gaussian model above. These round numbers were not fitted to 0.295, the earlier conversational guess of 0.40, the local 0.626 result, or a leaderboard score. **The table is not a forecast for our submission.**

| Assumed change | Effective error SD | Expected MRR@25 in this model | Lift in this model |
|---|---:|---:|---:|
| One channel, original error | 1.000 | 0.4143 | — |
| One channel, error SD reduced 10% | 0.900 | 0.4822 | +0.0679 |
| One channel, error SD reduced 20% | 0.800 | 0.5655 | +0.1513 |
| Three channels, same individual error, correlation 1.0 | 1.000 | 0.4143 | 0.0000 |
| Three channels, same individual error, correlation 0.9 | 0.966 | 0.4357 | +0.0214 |
| Three channels, same individual error, correlation 0.5 | 0.816 | 0.5507 | +0.1364 |
| Three independent channels, same individual error | 0.577 | 0.7886 | +0.3744 |
| Three channels, 20% less individual error, correlation 0.5 | 0.653 | 0.7120 | +0.2977 |

The large independent-channel gain is a consequence of strong assumptions, not evidence that three current public models will deliver it. They share spectra and training sources, and are unlikely to be independent unbiased measurements of the same ideal score.

Candidate burden alone changes the same model substantially:

| Candidates, with coverage and margins held fixed | Original error | 20% lower error SD |
|---|---:|---:|
| 25 | 0.6003 | 0.7180 |
| 100 | 0.4143 | 0.5655 |
| 500 | 0.2345 | 0.3806 |

This is why “the spectrum is 96% accurate” is not enough information to predict molecular identification. A single candidate-pair probability, the number of plausible competitors and their shared errors are different quantities.

![Mathematical sensitivity to error reduction, channel correlation and candidate burden; not a Kaggle forecast](evidence/geometry-fusion-20261210/lift-sensitivity.png)

[Vector PDF](evidence/geometry-fusion-20261210/lift-sensitivity.pdf), [all scenario values](evidence/geometry-fusion-20261210/scenarios.csv), [assumptions and numeric receipt](evidence/geometry-fusion-20261210/scenarios.json).

## 11. What would turn this into a defensible prediction?

On development data, I need the conditional margin distribution, candidate coverage, usable-condition rates, spectral-error calibration, and joint error patterns of G, N and L. One aggregate MRR cannot identify them. The same MRR can come from missing answers, systematic wrong first choices, or small margins among many nearly equivalent candidates. Those situations predict different responses to a new channel.

I would first measure a paired transition table: true rank before and after each proposed evidence improvement. This directly gives

$$\widehat\Delta=\frac1Q\sum_q[\psi_{25}(R'_q)-\psi_{25}(R_q)].$$

I would bootstrap whole molecular groups, with structure-family sensitivity analysis, rather than spectra or candidate rows. I would not tune against the public leaderboard. A model-based extrapolation would carry uncertainty in coverage, margins, error covariance and domain shift, and would be checked against an outer development fold before being used as a forecast.

The evaluation ladder is: reproduce a strong public pipeline; compare it with G on one candidate set; compare a constant mixture with each single channel; then consider quality-aware gating. Evaluate expanded retrieval separately. Always include G removed, conditions collapsed or permuted, fragment weights removed, missing evidence mislabeled as a perfect match, and duplicated-channel controls. Report correct-rank changes, losses as well as gains, MRR@25, candidate recall, availability, runtime and per-query contributions. Keep the available sealed validation set closed until the plan and selection rules are frozen.

No positive MRR guarantee follows from retaining an old method as a candidate inside a learned ensemble. Selection can overfit. A small training loss is not the external metric. The geometry needs an actual out-of-sample contribution, not a favorable initialization or a mandatory coefficient.

## 12. Reproduce the mathematics, not another molecular experiment

The calculator is [lift_model.py](../../research/geometric_ranker_20261208/lift_model.py). It reads no repository data. Its analytic controls are [test_lift_model.py](../../research/geometric_ranker_20261208/test_lift_model.py).

```powershell
python -m pip install -r research/geometric_ranker_20261208/requirements-lift.txt
python -m unittest discover -s research/geometric_ranker_20261208 -p 'test_lift_model.py' -v
python research/geometric_ranker_20261208/lift_model.py --out docs/research/evidence/geometry-fusion-20261210
python research/geometric_ranker_20261208/check_lift_model.py --out docs/research/evidence/geometry-fusion-20261210/checks.json
```

Use an isolated Python 3.12 environment. On Windows, create it with
`py -3.12 -m venv .venv-lift`, then substitute `.venv-lift\Scripts\python.exe`
for `python` in those commands. On macOS/Linux, use `python3.12 -m venv .venv-lift`
and `.venv-lift/bin/python`. The saved [check receipt](evidence/geometry-fusion-20261210/checks.json)
records the actual versions. PNG/PDF metadata can vary across platforms; numeric
agreement is checked by the analytic tests, not by figure byte hashes.

Eight checks cover exhaustive Bernoulli enumeration, the untruncated closed form, cutoff endpoints, the exchangeable random-rank null, coverage, duplicate channels, a biased-model counterexample, candidate burden and independent numerical integration. In the exchangeable null, the answer's rank is uniform and MRR is $cH_{\min(25,N)}/N$. Conditioning removed, the calculation fails that check. Reducing noise in a deliberately **negative** mean-margin model makes ranking worse: a gate against claiming unconditional benefit.

The independent quadrature cross-check initially exposed inadequate resolution at 192 nodes. Increasing it to 512 exposed a library overflow in extreme binomial probabilities. The calculator now uses log probabilities and passes the independent integration check. Neither correction changes an empirical result; no molecular data were read. Explicit removal controls are saved beside the scenario receipts.

GIGI can eventually hold versioned candidate objects, measured-condition availability, model provenance and the explanation ledger. This note does not claim those conditional scoring capabilities have been implemented in the engine. The running M5 and this calculator are Python computations. Any native implementation would need its own numerical and persistence parity gates.

What I want to learn next is specific: does better predicted chemistry make the geometric object more discriminative, and does that discrimination survive a strong competing pipeline? That is a better target than increasing the number of algorithms until one happens to move the leaderboard.
