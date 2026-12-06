//! Budgeted Bayesian model-discrimination design on a declared finite ensemble.
//! Known expected-information mathematics; no fitting or chemical validity claim.
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Particle {
    pub id: String,
    pub model_id: String,
    pub weight: f64,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Experiment {
    pub id: String,
    pub description: String,
    pub measurement_unit: String,
    pub cost: u32,
    pub available: bool,
    pub unavailable_reason: Option<String>,
    pub outcomes: Vec<String>,
    pub likelihoods: Option<Vec<Vec<f64>>>,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Observation {
    pub experiment_id: String,
    pub outcome: String,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct DesignRequest {
    #[serde(default)]
    pub strategy: Strategy,
    pub evidence_revision: String,
    pub state_definition: String,
    pub cost_unit: String,
    pub budget: u32,
    pub max_batch_size: usize,
    pub min_information_bits: f64,
    pub resolution_probability: f64,
    pub min_predictive_probability: f64,
    pub particles: Vec<Particle>,
    pub experiments: Vec<Experiment>,
    pub observations: Vec<Observation>,
}
#[derive(Clone, Copy, Debug, Default, Deserialize, Serialize, PartialEq)]
#[serde(rename_all = "snake_case")]
pub enum Strategy {
    #[default]
    ExhaustiveInformation,
    #[serde(alias = "geometry_greedy")]
    Voracity,
}
fn label(s: &str) -> bool {
    !s.trim().is_empty() && s.len() <= 512
}
fn validate(r: &DesignRequest) -> Result<(), String> {
    if !label(&r.evidence_revision) || !label(&r.state_definition) || !label(&r.cost_unit) {
        return Err("evidence_revision, state_definition and cost_unit require nonempty labels (max 512 bytes)".into());
    }
    if r.budget > 1_000_000 || !(1..=4).contains(&r.max_batch_size) {
        return Err(
            "budget must be <=1000000 integer cost units; max_batch_size must be 1..4".into(),
        );
    }
    if !r.min_information_bits.is_finite()
        || !(0.0..=16.0).contains(&r.min_information_bits)
        || !r.resolution_probability.is_finite()
        || r.resolution_probability <= 0.5
        || r.resolution_probability > 1.0
        || !r.min_predictive_probability.is_finite()
        || r.min_predictive_probability <= 0.0
        || r.min_predictive_probability >= 1.0
    {
        return Err("require min_information_bits in [0,16], resolution_probability in (0.5,1], min_predictive_probability in (0,1)".into());
    }
    if !(2..=128).contains(&r.particles.len())
        || r.experiments.len() > 24
        || r.observations.len() > 24
    {
        return Err("require 2..128 particles, at most 24 experiments and 24 observations; reduce the declared menu".into());
    }
    let mut ids = BTreeSet::new();
    let mut models = BTreeSet::new();
    let mut total = 0.0;
    for p in &r.particles {
        if !label(&p.id)
            || !ids.insert(&p.id)
            || !label(&p.model_id)
            || !p.weight.is_finite()
            || p.weight < 0.0
        {
            return Err(
                "particles require unique nonempty id, model_id and finite nonnegative weight"
                    .into(),
            );
        }
        total += p.weight;
        models.insert(&p.model_id);
    }
    if !(2..=16).contains(&models.len()) || !total.is_finite() || total <= 0.0 {
        return Err(
            "require 2..16 distinct models and a finite positive sum of particle weights".into(),
        );
    }
    ids.clear();
    for e in &r.experiments {
        if !label(&e.id)
            || !ids.insert(&e.id)
            || !label(&e.description)
            || !label(&e.measurement_unit)
            || e.cost == 0
            || e.cost > 1_000_000
        {
            return Err("experiments require unique nonempty id, description, measurement_unit and cost in 1..1000000".into());
        }
        if !e.available && !e.unavailable_reason.as_ref().is_some_and(|s| label(s)) {
            return Err(format!(
                "experiment '{}' is unavailable; supply unavailable_reason",
                e.id
            ));
        }
        let outcomes: BTreeSet<_> = e.outcomes.iter().collect();
        if !(2..=8).contains(&e.outcomes.len())
            || outcomes.len() != e.outcomes.len()
            || e.outcomes.iter().any(|x| !label(x))
        {
            return Err(format!(
                "experiment '{}' requires 2..8 distinct nonempty outcome labels",
                e.id
            ));
        }
        if let Some(table) = &e.likelihoods {
            if table.len() != r.particles.len() {
                return Err(format!("experiment '{}' needs one likelihood row per particle, in the declared particle order", e.id));
            }
            for (i, row) in table.iter().enumerate() {
                if row.len() != e.outcomes.len()
                    || row.iter().any(|x| !x.is_finite() || *x < 0.0 || *x > 1.0)
                    || (row.iter().sum::<f64>() - 1.0).abs() > 1e-10
                {
                    return Err(format!("experiment '{}' likelihood row {} must be finite nonnegative outcome probabilities summing to one", e.id, i));
                }
            }
        }
    }
    Ok(())
}
fn model_probs(r: &DesignRequest, w: &[f64]) -> BTreeMap<String, f64> {
    let mut out = BTreeMap::new();
    for (p, weight) in r.particles.iter().zip(w) {
        *out.entry(p.model_id.clone()).or_insert(0.0) += weight;
    }
    out
}
fn entropy(probs: impl Iterator<Item = f64>) -> f64 {
    probs.filter(|p| *p > 0.0).map(|p| -p * p.log2()).sum()
}
fn information(r: &DesignRequest, w: &[f64], plan: &[usize]) -> f64 {
    let prior = entropy(model_probs(r, w).values().copied());
    if plan.is_empty() {
        return 0.0;
    }
    let size: usize = plan
        .iter()
        .map(|i| r.experiments[*i].outcomes.len())
        .product();
    let mut conditional_entropy = 0.0;
    for event in 0..size {
        let mut quotient = event;
        let mut joint = w.to_vec();
        for i in plan {
            let experiment = &r.experiments[*i];
            let outcome = quotient % experiment.outcomes.len();
            quotient /= experiment.outcomes.len();
            for (p, weight) in joint.iter_mut().enumerate() {
                *weight *= experiment.likelihoods.as_ref().unwrap()[p][outcome];
            }
        }
        let mass: f64 = joint.iter().sum();
        if mass > 0.0 {
            let probs = model_probs(r, &joint);
            conditional_entropy += mass * entropy(probs.values().map(|p| p / mass));
        }
    }
    (prior - conditional_entropy).max(0.0)
}
struct Search<'a> {
    r: &'a DesignRequest,
    weights: &'a [f64],
    eligible: Vec<usize>,
    remaining: u32,
    work: usize,
    evaluated: usize,
    best: Vec<usize>,
    gain: f64,
    cost: u32,
}
impl Search<'_> {
    fn visit(
        &mut self,
        start: usize,
        plan: &mut Vec<usize>,
        cost: u32,
        outcomes: usize,
    ) -> Result<(), String> {
        if !plan.is_empty() {
            self.evaluated += 1;
            self.work += outcomes * self.weights.len() * (1 + plan.len());
            if self.evaluated > 4096 || self.work > 4_000_000 {
                return Err("design search exceeds 4096 batches or 4000000 particle-outcome work units; reduce menu, particle count, outcomes or max_batch_size; no partial optimum is returned".into());
            }
            let gain = information(self.r, self.weights, plan);
            // The first ID-sorted equal-cost tie is retained; empty beats zero information.
            if gain > self.gain + 1e-12 || ((gain - self.gain).abs() <= 1e-12 && cost < self.cost) {
                self.gain = gain;
                self.cost = cost;
                self.best = plan.clone();
            }
        }
        if plan.len() >= self.r.max_batch_size {
            return Ok(());
        }
        for j in start..self.eligible.len() {
            let i = self.eligible[j];
            let e = &self.r.experiments[i];
            if cost + e.cost > self.remaining {
                continue;
            }
            plan.push(i);
            self.visit(j + 1, plan, cost + e.cost, outcomes * e.outcomes.len())?;
            plan.pop();
        }
        Ok(())
    }
}
pub fn recommend(r: &DesignRequest) -> Result<Value, String> {
    validate(r)?;
    let total: f64 = r.particles.iter().map(|p| p.weight).sum();
    let mut weights: Vec<f64> = r.particles.iter().map(|p| p.weight / total).collect();
    let mut seen = BTreeSet::new();
    let mut spent = 0u32;
    let mut audits = Vec::new();
    let digest = format!(
        "{:x}",
        Sha256::digest(serde_json::to_vec(r).map_err(|e| e.to_string())?)
    );
    for observation in &r.observations {
        if !seen.insert(observation.experiment_id.clone()) {
            return Err("observations repeat an experiment_id; define distinct experimental units and their conditional noise assumptions before treating repeats as independent".into());
        }
        let e = r
            .experiments
            .iter()
            .find(|e| e.id == observation.experiment_id)
            .ok_or_else(|| {
                format!(
                    "observation experiment '{}' not found",
                    observation.experiment_id
                )
            })?;
        let k = e
            .outcomes
            .iter()
            .position(|x| x == &observation.outcome)
            .ok_or_else(|| format!("observation for '{}' has an unknown outcome label", e.id))?;
        let likelihoods = e.likelihoods.as_ref()
            .ok_or_else(|| format!("observation for '{}' requires predictive likelihoods; unavailable predictions cannot update beliefs", e.id))?;
        spent = spent
            .checked_add(e.cost)
            .ok_or("observation cost overflow")?;
        if spent > r.budget {
            return Err("observations already exceed budget; supply the total authorized budget including acquired measurements".into());
        }
        let mass: f64 = weights
            .iter()
            .enumerate()
            .map(|(p, w)| w * likelihoods[p][k])
            .sum();
        audits.push(json!({"experiment_id":e.id,"outcome":observation.outcome,"predictive_probability":mass}));
        if mass < r.min_predictive_probability {
            return Ok(
                json!({"schema_version":"next-measurement-v1","request_sha256":digest,
                "status":"unsupported_observation","reason":"observed outcome is below the declared predictive-probability floor; review model family, likelihoods and measurement before updating",
                "evidence_revision":r.evidence_revision,"observation_audit":audits,"spent_cost":spent,
                "recommended_batch":[],"posterior_models":model_probs(r,&weights),
                "notes":["Posterior covers accepted earlier observations only; the flagged observation was not assimilated.",
                         "This check cannot detect every form of model misspecification."]}),
            );
        }
        for (p, w) in weights.iter_mut().enumerate() {
            *w = *w * likelihoods[p][k] / mass;
        }
    }
    let probs = model_probs(r, &weights);
    let resolved = probs.values().copied().fold(0.0, f64::max) >= r.resolution_probability;
    let mut eligible = Vec::new();
    let mut excluded = Vec::new();
    for (i, e) in r.experiments.iter().enumerate() {
        let reason = if seen.contains(&e.id) {
            Some("already_observed")
        } else if !e.available {
            Some("unavailable")
        } else if e.likelihoods.is_none() {
            Some("predictive_evidence_unmeasured")
        } else {
            None
        };
        if let Some(reason) = reason {
            excluded.push(json!({"id":e.id,"reason":reason,"detail":e.unavailable_reason}));
        } else {
            eligible.push(i);
        }
    }
    eligible.sort_by(|a, b| r.experiments[*a].id.cmp(&r.experiments[*b].id));
    let mut search = Search {
        r,
        weights: &weights,
        eligible,
        remaining: r.budget - spent,
        work: 0,
        evaluated: 0,
        best: Vec::new(),
        gain: 0.0,
        cost: 0,
    };
    let mut geometry_steps = Vec::new();
    if !resolved {
        match r.strategy {
            Strategy::ExhaustiveInformation => search.visit(0, &mut Vec::new(), 0, 1)?,
            Strategy::Voracity => geometry_steps = geometric_greedy(&mut search)?,
        }
    }
    let recommended = !resolved && !search.best.is_empty() && search.gain > r.min_information_bits;
    let status = if resolved {
        "resolved_within_family"
    } else if recommended {
        "recommended"
    } else {
        "unresolved"
    };
    let reason = if resolved {
        "model probability meets the declared threshold, conditional on supplied priors and family"
    } else if recommended {
        "selected batch model information exceeds the declared floor within budget"
    } else if search.evaluated == 0 {
        "no supported affordable unobserved batch"
    } else {
        "selected search found no batch exceeding the declared model-information floor"
    };
    let describe = |i: &usize| {
        let e = &r.experiments[*i];
        json!({"id":e.id,"description":e.description,"measurement_unit":e.measurement_unit,"outcomes":e.outcomes,"cost":e.cost})
    };
    Ok(
        json!({"schema_version":"next-measurement-v1","request_sha256":digest,"evidence_revision":r.evidence_revision,
        "state_definition":r.state_definition,"status":status,"reason":reason,
        "recommended_batch":if recommended { search.best.iter().map(describe).collect::<Vec<_>>() } else { vec![] },
        "best_available_batch":search.best.iter().map(describe).collect::<Vec<_>>(),
        "expected_model_information_bits":search.gain,"model_entropy_bits":entropy(probs.values().copied()),
        "posterior_models":probs,"posterior_particles":r.particles.iter().zip(&weights).map(|(p,w)|json!({"id":p.id,"model_id":p.model_id,"weight":w})).collect::<Vec<_>>(),
        "cost_unit":r.cost_unit,"spent_cost":spent,"remaining_budget":r.budget-spent,
        "recommended_cost":if recommended { search.cost } else { 0 },
        "search":{"method":r.strategy,"evaluated_batches":search.evaluated,"work_units":search.work,"max_batch_size":r.max_batch_size},
        "geometry":{"coordinates":"square_root_model_predictive_probabilities","spread":geometry_spread(r,&weights,&search.best),"steps":geometry_steps},
        "excluded":excluded,"observation_audit":audits,
        "notes":["Expected information targets model identity, not nuisance-parameter precision.",
                 "GIGI Voracity uses posterior-weighted Hellinger spread and singleton/pair lookahead; it has no global optimality guarantee. best_available_batch means the best returned by the named search, not necessarily the exhaustive optimum.",
                 "Particle identity is shared across all experiments; integrate nuisance uncertainty after forming joint likelihoods.",
                 "Assumes measurement outcomes are independent conditional on the declared particle; encode shared calibration effects in that particle.",
                 "Finite prior/likelihood support and outcome bins are supplied by the caller; no fitting, automatic calibration or chemical validation.",
                 "The recommended set is a batch, not a promise that each member is individually informative; replanning after an outcome is allowed but was not optimized as a contingent policy.",
                 "Resolved means conditional on the declared model family and prior, including any prior concentration; it does not prove the true mechanism is included."]}),
    )
}

// Square-root embedding of nuisance-integrated MODEL predictive distributions.
// Integrate nuisance only AFTER forming each shared-particle joint likelihood.
fn geometry_spread(r: &DesignRequest, w: &[f64], plan: &[usize]) -> f64 {
    let priors = model_probs(r, w);
    let size: usize = plan
        .iter()
        .map(|i| r.experiments[*i].outcomes.len())
        .product();
    let mut barycenter_norm_squared = 0.0;
    for event in 0..size {
        let mut quotient = event;
        let mut joint = w.to_vec();
        for i in plan {
            let e = &r.experiments[*i];
            let outcome = quotient % e.outcomes.len();
            quotient /= e.outcomes.len();
            for (p, weight) in joint.iter_mut().enumerate() {
                let probability = e.likelihoods.as_ref().unwrap()[p][outcome];
                *weight *= probability;
            }
        }
        let model_joint = model_probs(r, &joint);
        let coordinate: f64 = priors
            .iter()
            .filter(|(_, prior)| **prior > 0.0)
            .map(|(model, prior)| prior * (model_joint[model] / prior).sqrt())
            .sum();
        barycenter_norm_squared += coordinate * coordinate;
    }
    (1.0 - barycenter_norm_squared).clamp(0.0, 1.0)
}
fn geometric_greedy(search: &mut Search<'_>) -> Result<Vec<Value>, String> {
    let mut plan = Vec::new();
    let mut spread = 0.0;
    let mut cost = 0;
    let mut steps = Vec::new();
    let mut cache = BTreeMap::<Vec<usize>, f64>::new();
    loop {
        let mut best = plan.clone();
        let mut best_rate = 1e-12;
        let mut best_cost = 0;
        let mut best_spread = spread;
        let mut candidates = Vec::new();
        let remaining: Vec<_> = search
            .eligible
            .iter()
            .copied()
            .filter(|i| !plan.contains(i))
            .collect();
        let mut blocks = Vec::new();
        for (a, i) in remaining.iter().enumerate() {
            blocks.push(vec![*i]);
            for j in remaining.iter().skip(a + 1) {
                blocks.push(vec![*i, *j]);
            }
        }
        // ID-sorted complete plans make the last tie-break deterministic.
        blocks.sort_by_key(|b| {
            b.iter()
                .map(|i| &search.r.experiments[*i].id)
                .collect::<Vec<_>>()
        });
        for block in blocks {
            if plan.len() + block.len() > search.r.max_batch_size {
                continue;
            }
            let added_cost: u32 = block.iter().map(|i| search.r.experiments[*i].cost).sum();
            if cost + added_cost > search.remaining {
                continue;
            }
            let mut next = plan.clone();
            next.extend(block.iter().copied());
            next.sort_by_key(|i| &search.r.experiments[*i].id);
            let next_spread = if let Some(value) = cache.get(&next) {
                *value
            } else {
                let outcomes: usize = next
                    .iter()
                    .map(|i| search.r.experiments[*i].outcomes.len())
                    .product();
                search.evaluated += 1;
                // Conservative charge includes final information evaluation too.
                search.work += 2 * outcomes * search.weights.len() * (1 + next.len());
                if search.evaluated > 4096 || search.work > 4_000_000 {
                    return Err("design search exceeds 4096 batches or 4000000 particle-outcome work units; reduce the design; no partial recommendation is returned".into());
                }
                let value = geometry_spread(search.r, search.weights, &next);
                cache.insert(next.clone(), value);
                value
            };
            let rate = (next_spread - spread) / added_cost as f64;
            candidates.push(json!({"added":block.iter().map(|i| &search.r.experiments[*i].id).collect::<Vec<_>>(),
                "spread":next_spread,"marginal_spread":next_spread-spread,"added_cost":added_cost,
                "marginal_spread_per_cost":rate}));
            if rate > best_rate + 1e-12
                || (rate > 1e-12 && (rate - best_rate).abs() <= 1e-12 && added_cost < best_cost)
            {
                best = next;
                best_rate = rate;
                best_cost = added_cost;
                best_spread = next_spread;
            }
        }
        if best == plan {
            break;
        }
        cost += best_cost;
        plan = best;
        spread = best_spread;
        steps.push(
            json!({"selected":plan.iter().map(|i| &search.r.experiments[*i].id).collect::<Vec<_>>(),
            "spread":spread,"cost":cost,"candidates":candidates}),
        );
        if plan.len() >= search.r.max_batch_size {
            break;
        }
    }
    search.best = plan;
    search.cost = cost;
    search.gain = information(search.r, search.weights, &search.best);
    Ok(steps)
}
