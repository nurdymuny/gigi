//! Explicit phosphorus response calculations. See docs/FORCED_RESPONSE_SPEC.md.
use serde::{Deserialize, Serialize};
use serde_json::Value;

#[derive(Clone, Copy, Debug, Deserialize, Serialize)]
pub enum MassUnit {
    #[serde(rename = "ug_P")]
    Ug,
    #[serde(rename = "mg_P")]
    Mg,
    #[serde(rename = "g_P")]
    G,
}
#[derive(Clone, Copy, Debug, Deserialize, Serialize)]
pub enum TimeUnit {
    #[serde(rename = "s")]
    Second,
    #[serde(rename = "min")]
    Minute,
    #[serde(rename = "h")]
    Hour,
}
#[derive(Clone, Copy, Debug, Deserialize, Serialize)]
pub enum Denominator {
    #[serde(rename = "amount")]
    Amount,
    #[serde(rename = "s")]
    Second,
    #[serde(rename = "min")]
    Minute,
    #[serde(rename = "h")]
    Hour,
    #[serde(rename = "L")]
    Litre,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct StateQuantity {
    pub name: String,
    pub mass_unit: MassUnit,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct InputQuantity {
    pub name: String,
    pub mass_unit: MassUnit,
    pub time_unit: TimeUnit,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct OutputQuantity {
    pub name: String,
    pub mass_unit: MassUnit,
    pub denominator: Denominator,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Phase {
    pub name: String,
    pub duration: f64,
    pub a: Vec<Vec<f64>>,
    pub b: Vec<Vec<f64>>,
    pub c: Vec<Vec<f64>>,
    pub d: Vec<Vec<f64>>,
    pub source: Vec<f64>,
    pub offset: Vec<f64>,
    pub inputs: Vec<f64>,
    pub export_rates: Vec<f64>,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct ForcedRequest {
    pub model_id: String,
    pub model_revision: String,
    pub clock_origin: String,
    pub initial_state_source: String,
    pub input_source: String,
    pub time_unit: TimeUnit,
    pub states: Vec<StateQuantity>,
    pub inputs: Vec<InputQuantity>,
    pub outputs: Vec<OutputQuantity>,
    pub initial_state: Vec<f64>,
    pub phases: Vec<Phase>,
    pub observation_times: Vec<f64>,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Trace {
    pub name: String,
    pub source: String,
    pub clock_origin: String,
    pub time_unit: TimeUnit,
    pub mass_unit: MassUnit,
    pub times: Vec<f64>,
    pub concentration: Vec<f64>,
    pub flow: Vec<f64>,
}
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct TraceRequest {
    pub left: Trace,
    pub right: Trace,
    pub window_seconds: [f64; 2],
    pub max_gap_seconds: f64,
    pub interpolation: String,
}

use nalgebra::{DMatrix, DVector};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::collections::HashSet;

impl MassUnit {
    fn mg(self) -> f64 {
        match self {
            Self::Ug => 0.001,
            Self::Mg => 1.0,
            Self::G => 1000.0,
        }
    }
}
impl TimeUnit {
    fn seconds(self) -> f64 {
        match self {
            Self::Second => 1.0,
            Self::Minute => 60.0,
            Self::Hour => 3600.0,
        }
    }
}
fn label(value: &str, field: &str) -> Result<(), String> {
    if value.trim().is_empty() || value.len() > 256 {
        return Err(format!(
            "{field} must be nonblank and at most 256 bytes; name the declared source or quantity"
        ));
    }
    Ok(())
}
fn number(value: f64, field: &str) -> Result<(), String> {
    if !value.is_finite() || value.abs() > 1e12 {
        return Err(format!(
            "{field} must be finite with magnitude <= 1e12 in its declared units"
        ));
    }
    Ok(())
}
fn nonnegative(value: f64, field: &str) -> Result<(), String> {
    number(value, field)?;
    if value < 0.0 {
        return Err(format!("{field} must be nonnegative; declare a physical P input/inventory instead of clipping it"));
    }
    Ok(())
}
fn vector(values: &[f64], n: usize, field: &str) -> Result<(), String> {
    if values.len() != n {
        return Err(format!(
            "{field} requires {n} entries, including explicit zeroes; got {}",
            values.len()
        ));
    }
    for &v in values {
        number(v, field)?;
    }
    Ok(())
}
fn matrix(values: &[Vec<f64>], rows: usize, cols: usize, field: &str) -> Result<(), String> {
    if values.len() != rows {
        return Err(format!(
            "{field} requires {rows} rows; supply the complete matrix"
        ));
    }
    for row in values {
        vector(row, cols, field)?;
    }
    Ok(())
}
fn names<'a>(values: impl Iterator<Item = &'a str>, field: &str) -> Result<(), String> {
    let mut seen = HashSet::new();
    for name in values {
        label(name, field)?;
        if !seen.insert(name) {
            return Err(format!(
                "{field} contains duplicate '{name}'; use distinct names"
            ));
        }
    }
    Ok(())
}
fn digest<T: Serialize>(value: &T) -> Result<String, String> {
    let bytes =
        serde_json::to_vec(value).map_err(|e| format!("request cannot be serialized: {e}"))?;
    Ok(format!("{:x}", Sha256::digest(bytes)))
}

struct CanonicalPhase {
    generator: DMatrix<f64>,
    input_rate: f64,
}
fn canonical_phase(
    req: &ForcedRequest,
    p: &Phase,
) -> Result<(DMatrix<f64>, DVector<f64>, DVector<f64>, f64), String> {
    let n = req.states.len();
    let inputs = req.inputs.len();
    let outputs = req.outputs.len();
    for (name, rows, cols, value) in [
        ("a", n, n, &p.a),
        ("b", n, inputs, &p.b),
        ("c", outputs, n, &p.c),
        ("d", outputs, inputs, &p.d),
    ] {
        matrix(value, rows, cols, &format!("phase '{}' {name}", p.name))?;
    }
    for (name, len, value) in [
        ("source", n, &p.source),
        ("offset", outputs, &p.offset),
        ("inputs", inputs, &p.inputs),
        ("export_rates", n, &p.export_rates),
    ] {
        vector(value, len, &format!("phase '{}' {name}", p.name))?;
    }
    let clock = req.time_unit.seconds();
    let mass: Vec<_> = req.states.iter().map(|s| s.mass_unit.mg()).collect();
    let input_scale: Vec<_> = req
        .inputs
        .iter()
        .map(|s| s.mass_unit.mg() / s.time_unit.seconds())
        .collect();
    let mut a = DMatrix::zeros(n, n);
    let mut forcing = DVector::zeros(n);
    let mut export = DVector::zeros(n);
    let mut input_rate = 0.0;
    for j in 0..inputs {
        nonnegative(p.inputs[j], "phase inputs")?;
        input_rate += p.inputs[j] * input_scale[j];
    }
    for i in 0..n {
        nonnegative(p.source[i], "phase source")?;
        nonnegative(p.export_rates[i], "phase export_rates")?;
        input_rate += p.source[i] * mass[i] / clock;
        export[i] = p.export_rates[i] / clock;
        for j in 0..n {
            if i != j && p.a[i][j] < 0.0 {
                return Err(format!(
                    "phase '{}' a off-diagonal ({i},{j}) must be nonnegative for P compartments",
                    p.name
                ));
            }
            if i == j && p.a[i][j] > 0.0 {
                return Err(format!("phase '{}' a diagonal {i} must be nonpositive; declare external sources explicitly",p.name));
            }
            a[(i, j)] = p.a[i][j] * mass[i] / (mass[j] * clock);
        }
        let mut raw = p.source[i];
        for j in 0..inputs {
            nonnegative(p.b[i][j], "phase b allocation")?;
            raw += p.b[i][j] * p.inputs[j];
        }
        forcing[i] = raw * mass[i] / clock;
    }
    for j in 0..n {
        let residual = a.column(j).sum() + export[j];
        let scale = a.column(j).iter().map(|v| v.abs()).sum::<f64>() + export[j].abs();
        if residual.abs() > 1e-12 * scale {
            return Err(format!("phase '{}' a/export column {j} does not conserve phosphorus; declare every export and internal transfer in the state units",p.name));
        }
    }
    for j in 0..inputs {
        let allocated = (0..n).map(|i| p.b[i][j] * mass[i] / clock).sum::<f64>();
        if (allocated - input_scale[j]).abs() > 1e-12 * allocated.abs().max(input_scale[j]) {
            return Err(format!("phase '{}' input column {j} does not allocate the declared mass/time flux; convert b with the input and state units",p.name));
        }
    }
    if !input_rate.is_finite() || !forcing.iter().chain(a.iter()).all(|x| x.is_finite()) {
        return Err("converted model is nonfinite; rescale the declared units".into());
    }
    Ok((a, forcing, export, input_rate))
}

struct Ledger {
    initial: f64,
    input: f64,
    exported: f64,
    steps: usize,
    max_semigroup_residual: f64,
    max_balance_residual: f64,
    minimum_state: f64,
}
impl Ledger {
    fn residual(&self, state: &DVector<f64>) -> f64 {
        self.initial + self.input - self.exported - state.sum()
    }
    fn advance(
        &mut self,
        state: &mut DVector<f64>,
        p: &CanonicalPhase,
        seconds: f64,
        scale: f64,
    ) -> Result<(), String> {
        if !seconds.is_finite() || seconds <= 0.0 {
            return Err(
                "clock increment must be finite and positive; supply distinct representable times"
                    .into(),
            );
        }
        let norm = p
            .generator
            .column_iter()
            .map(|c| c.iter().map(|x| x.abs()).sum::<f64>())
            .fold(0.0_f64, f64::max);
        let demand = (norm * seconds / 32.0).ceil().max(1.0);
        if !demand.is_finite() || demand > 8192.0 || self.steps + demand as usize > 8192 {
            return Err("forced-response work limit exceeds 8192 internal steps; shorten the horizon or reduce the model's rate scale (do not invent measurements)".into());
        }
        let count = demand as usize;
        let h = seconds / count as f64;
        let argument = &p.generator * h;
        let full = argument.exp();
        let half = (&argument * 0.5).exp();
        if !full.iter().chain(half.iter()).all(|x| x.is_finite()) {
            return Err("matrix exponential produced nonfinite values; rescale or shorten the model horizon".into());
        }
        let residual = (&full - &half * &half).norm() / full.norm().max(1.0);
        if !residual.is_finite() || residual > 5e-10 {
            return Err(
                "matrix exponential semigroup diagnostic exceeds 5e-10; model calculation refused"
                    .into(),
            );
        }
        self.max_semigroup_residual = self.max_semigroup_residual.max(residual);
        let n = state.len();
        for _ in 0..count {
            let mut z = DVector::zeros(n + 2);
            for i in 0..n {
                z[i] = state[i] / scale;
            }
            z[n] = 1.0;
            let next = &full * z;
            if !next.iter().all(|x| x.is_finite()) {
                return Err("propagated state is nonfinite; model calculation refused".into());
            }
            for i in 0..n {
                state[i] = next[i] * scale;
            }
            self.input += p.input_rate * h;
            let exported = next[n + 1] * scale;
            self.exported += exported;
            self.steps += 1;
            let tolerance = 1e-12 + 1e-10 * (self.initial + self.input + self.exported.abs());
            let minimum = state.iter().copied().fold(f64::INFINITY, f64::min);
            self.minimum_state = self.minimum_state.min(minimum);
            let balance = self.residual(state);
            self.max_balance_residual = self.max_balance_residual.max(balance.abs());
            if minimum < -tolerance || exported < -tolerance {
                return Err(
                    "propagation violates phosphorus positivity; values were not clipped".into(),
                );
            }
            if !balance.is_finite() || balance.abs() > tolerance {
                return Err("propagation violates phosphorus mass balance; initial plus input must equal inventory plus export".into());
            }
        }
        Ok(())
    }
    fn json(&self, state: &DVector<f64>) -> Value {
        json!({"initial_mg_p":self.initial,"input_mg_p":self.input,"exported_mg_p":self.exported,"remaining_mg_p":state.sum(),"balance_residual_mg_p":self.residual(state)})
    }
}
fn sample(
    req: &ForcedRequest,
    p: &Phase,
    time: f64,
    state: &DVector<f64>,
    ledger: &Ledger,
) -> Result<Value, String> {
    let declared: Vec<_> = state
        .iter()
        .zip(&req.states)
        .map(|(x, s)| x / s.mass_unit.mg())
        .collect();
    let output: Vec<_> = (0..req.outputs.len())
        .map(|i| {
            p.c[i]
                .iter()
                .zip(&declared)
                .map(|(c, x)| c * x)
                .sum::<f64>()
                + p.d[i]
                    .iter()
                    .zip(&p.inputs)
                    .map(|(d, u)| d * u)
                    .sum::<f64>()
                + p.offset[i]
        })
        .collect();
    if !output.iter().chain(declared.iter()).all(|x| x.is_finite()) {
        return Err("readout is nonfinite; correct its coefficients and units".into());
    }
    Ok(
        json!({"time":time,"phase":p.name,"state":declared,"output":output,"ledger":ledger.json(state)}),
    )
}

pub fn forced_response(req: &ForcedRequest) -> Result<Value, String> {
    for (field, value) in [
        ("model_id", &req.model_id),
        ("model_revision", &req.model_revision),
        ("clock_origin", &req.clock_origin),
        ("initial_state_source", &req.initial_state_source),
        ("input_source", &req.input_source),
    ] {
        label(value, field)?;
    }
    let n = req.states.len();
    if !(1..=32).contains(&n)
        || !(1..=8).contains(&req.inputs.len())
        || !(1..=8).contains(&req.outputs.len())
    {
        return Err(
            "forced-response requires 1..32 states and 1..8 input and output channels".into(),
        );
    }
    if !(1..=64).contains(&req.phases.len()) || !(2..=4096).contains(&req.observation_times.len()) {
        return Err("forced-response requires 1..64 phases and 2..4096 observation times".into());
    }
    names(req.states.iter().map(|s| s.name.as_str()), "states")?;
    names(req.inputs.iter().map(|s| s.name.as_str()), "inputs")?;
    names(req.outputs.iter().map(|s| s.name.as_str()), "outputs")?;
    names(req.phases.iter().map(|s| s.name.as_str()), "phases")?;
    vector(&req.initial_state, n, "initial_state")?;
    for &x in &req.initial_state {
        nonnegative(x, "initial_state")?;
    }
    for &t in &req.observation_times {
        nonnegative(t, "observation_times")?;
    }
    if req.observation_times.windows(2).any(|w| w[1] <= w[0]) {
        return Err("observation_times must be strictly increasing; no sorting or duplicate clocks are allowed".into());
    }
    let mut ends = Vec::new();
    let mut end = 0.0;
    let mut models = Vec::new();
    let initial = DVector::from_iterator(
        n,
        req.initial_state
            .iter()
            .zip(&req.states)
            .map(|(x, s)| x * s.mass_unit.mg()),
    );
    let mut total_available = initial.sum();
    for p in &req.phases {
        number(p.duration, "phase duration")?;
        if p.duration <= 0.0 || end + p.duration <= end {
            return Err("phase duration must advance the representable clock; use a positive duration and appropriate units".into());
        }
        end += p.duration;
        number(end, "phase horizon")?;
        ends.push(end);
        let model = canonical_phase(req, p)?;
        total_available += model.3 * p.duration * req.time_unit.seconds();
        models.push(model);
    }
    if req.observation_times[0] != 0.0 || *req.observation_times.last().unwrap() != end {
        return Err(format!("observation_times must cover the full horizon from 0 to {end:?} in model clock units; use the accumulated phase duration"));
    }
    if !total_available.is_finite() {
        return Err("total declared P is nonfinite; correct input rates and duration".into());
    }
    let scale = if total_available > 0.0 {
        total_available
    } else {
        1.0
    };
    let canonical: Vec<_> = models
        .into_iter()
        .map(|(a, f, r, input_rate)| {
            let mut g = DMatrix::zeros(n + 2, n + 2);
            for i in 0..n {
                for j in 0..n {
                    g[(i, j)] = a[(i, j)];
                }
                g[(i, n)] = f[i] / scale;
                g[(n + 1, i)] = r[i];
            }
            CanonicalPhase {
                generator: g,
                input_rate,
            }
        })
        .collect();
    let mut state = initial.clone();
    let mut ledger = Ledger {
        initial: initial.sum(),
        input: 0.0,
        exported: 0.0,
        steps: 0,
        max_semigroup_residual: 0.0,
        max_balance_residual: 0.0,
        minimum_state: initial.iter().copied().fold(f64::INFINITY, f64::min),
    };
    let mut samples = vec![sample(req, &req.phases[0], 0.0, &state, &ledger)?];
    let mut phase_ledgers = Vec::new();
    let mut cursor = 1;
    let mut time = 0.0;
    for (phase_index, p) in req.phases.iter().enumerate() {
        let mut phase_state = state.clone();
        let start = time;
        let start_inventory = state.sum();
        let start_input = ledger.input;
        let start_export = ledger.exported;
        while time < ends[phase_index] {
            let target = req.observation_times[cursor].min(ends[phase_index]);
            let seconds = (target - time) * req.time_unit.seconds();
            ledger.advance(&mut phase_state, &canonical[phase_index], seconds, scale)?;
            time = target;
            if req.observation_times[cursor] == time {
                let readout_phase =
                    if time == ends[phase_index] && phase_index + 1 < req.phases.len() {
                        phase_index + 1
                    } else {
                        phase_index
                    };
                samples.push(sample(
                    req,
                    &req.phases[readout_phase],
                    time,
                    &phase_state,
                    &ledger,
                )?);
                cursor += 1;
            }
        }
        state = phase_state;
        phase_ledgers.push(json!({"phase":p.name,"start":start,"end":time,"initial_mg_p":start_inventory,"input_mg_p":ledger.input-start_input,"exported_mg_p":ledger.exported-start_export,"remaining_mg_p":state.sum(),"balance_residual_mg_p":start_inventory+(ledger.input-start_input)-(ledger.exported-start_export)-state.sum()}));
    }
    let peaks:Vec<_>=(0..req.outputs.len()).map(|j|{
        let best=samples.iter().max_by(|a,b|a["output"][j].as_f64().unwrap().total_cmp(&b["output"][j].as_f64().unwrap())).unwrap();
        json!({"name":req.outputs[j].name,"time":best["time"],"value":best["output"][j],"scope":"requested_samples_only"})
    }).collect();
    Ok(
        json!({"schema_version":"forced-response-v1","request_sha256":digest(req)?,"model_id":req.model_id,"model_revision":req.model_revision,"clock_origin":req.clock_origin,"time_unit":req.time_unit,"states":req.states,"inputs":req.inputs,"outputs":req.outputs,
        "samples":samples,"phases":phase_ledgers,"ledger":ledger.json(&state),"sampled_output_peaks":peaks,
        "diagnostics":{"internal_steps":ledger.steps,"max_semigroup_relative_residual":ledger.max_semigroup_residual,"max_balance_residual_mg_p":ledger.max_balance_residual,"minimum_state_mg_p":ledger.minimum_state},
        "scope":"conditional_piecewise_linear_phosphorus_model","predictive_uncertainty":"not_quantified",
        "notes":["All clocks are used in physical units; no time warping or state reset between phases.","Readouts are right-continuous at interior phase boundaries; final sample uses the last phase.","Inventory and export are integrated from the supplied model, not measured chemical truth.","Numerical residual checks are not forward-error certificates or statistical confidence intervals.","Peaks cover requested samples only; no continuous-time peak is certified.","Readout coefficients and source identities are caller declarations; signed readouts are not the phosphorus ledger.","No sample withdrawal, state jump or volume-change event is inferred. Tiny numerical negatives, if any, are retained and disclosed."]}),
    )
}

struct CanonicalTrace {
    times: Vec<f64>,
    concentration: Vec<f64>,
    flow: Vec<f64>,
}
fn trace_data(t: &Trace, max_gap: f64) -> Result<CanonicalTrace, String> {
    label(&t.name, "trace name")?;
    label(&t.source, "trace source")?;
    label(&t.clock_origin, "trace clock_origin")?;
    let n = t.times.len();
    if !(2..=4096).contains(&n) {
        return Err("each trace requires 2..4096 observations".into());
    }
    vector(&t.concentration, n, "trace concentration")?;
    vector(&t.flow, n, "trace flow")?;
    for &v in &t.times {
        number(v, "trace times")?;
    }
    for &v in &t.concentration {
        nonnegative(v, "trace concentration")?;
    }
    for &v in &t.flow {
        nonnegative(v, "trace flow")?;
    }
    let times: Vec<_> = t.times.iter().map(|v| v * t.time_unit.seconds()).collect();
    for pair in times.windows(2) {
        if pair[1] <= pair[0] {
            return Err("trace times must be strictly increasing in real time; duplicate clocks are refused".into());
        }
        if pair[1] - pair[0] > max_gap {
            return Err("trace gap exceeds max_gap_seconds; supply adequate measurements or an explicitly justified gap policy".into());
        }
    }
    Ok(CanonicalTrace {
        times,
        concentration: t
            .concentration
            .iter()
            .map(|v| v * t.mass_unit.mg())
            .collect(),
        flow: t.flow.iter().map(|v| v / t.time_unit.seconds()).collect(),
    })
}
fn at(t: &CanonicalTrace, time: f64) -> (f64, f64) {
    let i = t
        .times
        .partition_point(|x| *x <= time)
        .saturating_sub(1)
        .min(t.times.len() - 2);
    let fraction = (time - t.times[i]) / (t.times[i + 1] - t.times[i]);
    (
        t.concentration[i] + fraction * (t.concentration[i + 1] - t.concentration[i]),
        t.flow[i] + fraction * (t.flow[i + 1] - t.flow[i]),
    )
}
fn trace_summary(t: &CanonicalTrace, grid: &[f64]) -> Value {
    let mut mass = 0.0;
    let mut moment = 0.0;
    let mut interpolated_peak = f64::NEG_INFINITY;
    let mut peak_time = grid[0];
    for &time in grid {
        let (c, _) = at(t, time);
        if c > interpolated_peak {
            interpolated_peak = c;
            peak_time = time;
        }
    }
    for w in grid.windows(2) {
        let dt = w[1] - w[0];
        let (c0, q0) = at(t, w[0]);
        let (c1, q1) = at(t, w[1]);
        // Bernstein coefficients keep the nonnegative product integral free
        // of cancellation when both concentration and flow fall sharply.
        let a = c0 * q0;
        let b = (c0 * q1 + c1 * q0) / 2.0;
        let c = c1 * q1;
        let integral = (a + b + c) / 3.0;
        mass += dt * integral;
        moment += dt * (w[0] * integral + dt * (a / 12.0 + b / 6.0 + c / 4.0));
    }
    let observed = t
        .times
        .iter()
        .enumerate()
        .filter(|(_, time)| **time >= grid[0] && **time <= *grid.last().unwrap())
        .max_by(|(i, _), (j, _)| t.concentration[*i].total_cmp(&t.concentration[*j]));
    let observed_peak = observed
        .map(|(i, time)| json!({"time_seconds":time,"concentration_mg_l":t.concentration[i]}));
    json!({"exported_mg_p":mass,"mean_arrival_seconds":if mass>0.0 {Some(moment/mass)} else {None},"observed_sample_peak":observed_peak,"interpolated_curve_peak":{"time_seconds":peak_time,"concentration_mg_l":interpolated_peak},"observed_span_seconds":[t.times[0],t.times[t.times.len()-1]],"outside_window_seconds":[grid[0]-t.times[0],t.times[t.times.len()-1]-grid[grid.len()-1]],"observation_count":t.times.len()})
}
pub fn response_trace(req: &TraceRequest) -> Result<Value, String> {
    if req.interpolation != "linear" {
        return Err("interpolation must explicitly be 'linear'; no implicit reconstruction or time warping is supported".into());
    }
    number(req.max_gap_seconds, "max_gap_seconds")?;
    if req.max_gap_seconds <= 0.0 {
        return Err("max_gap_seconds must be positive".into());
    }
    for &v in &req.window_seconds {
        number(v, "window_seconds")?;
    }
    let [start, end] = req.window_seconds;
    if end <= start {
        return Err("window_seconds must have a strictly positive duration".into());
    }
    if req.left.clock_origin != req.right.clock_origin {
        return Err("trace clock_origin values differ; establish a common physical origin without fitted shifts".into());
    }
    let left = trace_data(&req.left, req.max_gap_seconds)?;
    let right = trace_data(&req.right, req.max_gap_seconds)?;
    for t in [&left, &right] {
        if t.times[0] > start || *t.times.last().unwrap() < end {
            return Err(
                "both traces must cover the entire window_seconds; extrapolation is refused".into(),
            );
        }
    }
    let mut grid = vec![start, end];
    for t in [&left, &right] {
        grid.extend(t.times.iter().copied().filter(|v| *v > start && *v < end));
    }
    grid.sort_by(f64::total_cmp);
    grid.dedup();
    let mut absolute = 0.0;
    let mut squared = 0.0;
    let mut max_abs = 0.0_f64;
    for w in grid.windows(2) {
        let d0 = at(&left, w[0]).0 - at(&right, w[0]).0;
        let d1 = at(&left, w[1]).0 - at(&right, w[1]).0;
        let dt = w[1] - w[0];
        squared += dt * (d0 * d0 + d0 * d1 + d1 * d1) / 3.0;
        absolute += if d0 * d1 < 0.0 {
            dt * (d0 * d0 + d1 * d1) / (2.0 * (d0.abs() + d1.abs()))
        } else {
            dt * (d0.abs() + d1.abs()) / 2.0
        };
        max_abs = max_abs.max(d0.abs()).max(d1.abs());
    }
    let ls = trace_summary(&left, &grid);
    let rs = trace_summary(&right, &grid);
    Ok(
        json!({"schema_version":"response-trace-v1","request_sha256":digest(req)?,"scope":"declared_piecewise_linear_records_only","clock_origin":req.left.clock_origin,"window_seconds":req.window_seconds,"integration_knots":grid.len(),
        "delta_export_mg_p_right_minus_left":rs["exported_mg_p"].as_f64().unwrap()-ls["exported_mg_p"].as_f64().unwrap(),"left":ls,"right":rs,
        "concentration_mae_mg_l":absolute/(end-start),"concentration_rmse_mg_l":(squared/(end-start)).sqrt(),"max_interpolated_concentration_difference_mg_l":max_abs,"measurement_uncertainty":"not_quantified",
        "notes":["Concentration and flow are each piecewise linear in the real clock; their product is integrated analytically.","No time warping, fitted clock offset, per-curve normalization or extrapolation is applied.","Mass and arrival moments refer only to the declared window; records outside it are disclosed separately.","Interpolated extrema and integrals are conditional on the chosen reconstruction, not certified unobserved measurements.","Missing analytical precision remains unknown; these comparisons have no statistical significance claim."]}),
    )
}
