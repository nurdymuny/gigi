mod math;

use crate::engine::Engine;
use crate::types::{FieldType, Record, Value};
use math::{track, Status, MAX_ENTRY, MAX_N};
use nalgebra::DMatrix;

pub use math::Options;

#[derive(Debug, Clone, PartialEq)]
pub struct Request {
    pub left: String,
    pub right: String,
    pub form: String,
    pub metric: String,
    pub chart: String,
    pub operator: String,
    pub options: Options,
}

pub struct Snapshot {
    left: DMatrix<f64>,
    right: DMatrix<f64>,
    metric: DMatrix<f64>,
}

pub fn snapshot(engine: &Engine, req: &Request) -> Result<Snapshot, String> {
    let fields = ["vertex_a", "vertex_b", req.form.as_str(), req.metric.as_str()];
    if fields.iter().enumerate().any(|(i, f)| fields[..i].contains(f)) {
        return Err("TRACK_MODE endpoint, form, and metric fields must be distinct".into());
    }
    let read = |name: &str| -> Result<_, String> {
        let store = engine.bundle(name).ok_or_else(|| format!("No bundle: {name}"))?;
        let schema = store.schema();
        let label = format!("TRACK_MODE bundle '{name}'");
        for (index, field) in fields.iter().enumerate() {
            let base = schema.base_fields.iter().find(|f| &f.name == field);
            let fiber = schema.fiber_fields.iter().position(|f| &f.name == field);
            if index < 2 && base.is_none() {
                return Err(format!("{label} needs numeric base key '{field}'"));
            }
            let def = base.or_else(|| fiber.map(|i| &schema.fiber_fields[i]))
                .ok_or_else(|| format!("{label} has no field '{field}'"))?;
            let transformed = fiber.and_then(|i| schema.gauge_key.as_ref()?.transforms.get(i))
                .is_some_and(|t| !matches!(t, crate::crypto::FieldTransform::Identity));
            if def.field_type != FieldType::Numeric || def.default != Value::Null
                || def.encryption.is_encrypted() || transformed
            {
                return Err(format!("{label} field '{field}' must be numeric, clear, and have no default or transform"));
            }
        }

        let records = store.len();
        let n = (2..=MAX_N).find(|n| triangular(*n) == records).ok_or_else(|| {
            format!("{label} needs one complete upper triangle (dimension 2..={MAX_N}); got {records} records")
        })?;
        let read_number = |row: &Record, field: &str| -> Result<f64, String> {
            let value = match row.get(field) {
                Some(Value::Float(x)) => Some(*x),
                Some(Value::Integer(i)) if (*i as f64) as i128 == i128::from(*i) => Some(*i as f64),
                _ => None,
            };
            value.filter(|x| x.is_finite() && x.abs() <= MAX_ENTRY).ok_or_else(|| {
                format!("{label} field '{field}' needs a finite original number bounded by {MAX_ENTRY}")
            })
        };
        let idx = |row: &Record, field: &str| -> Result<usize, String> {
            let value = read_number(row, field)?;
            if value.fract() != 0. || value < 0. || value >= n as f64 {
                return Err(format!("{label} field '{field}' must be an integer index in 0..{n}; got {value}"));
            }
            Ok(value as usize)
        };
        let mut seen = vec![false; n * n];
        let (mut a, mut m) = (DMatrix::zeros(n, n), DMatrix::zeros(n, n));
        let mut used = 0;
        for row in store.records().take(records + 1) {
            let (i, j) = (idx(&row, fields[0])?, idx(&row, fields[1])?);
            if i > j || seen[i * n + j] {
                return Err(format!("{label} needs a single upper-triangle record at ({i},{j})"));
            }
            seen[i * n + j] = true;
            let h = read_number(&row, fields[2])?;
            let weight = read_number(&row, fields[3])?;
            a[(i, j)] = h;
            a[(j, i)] = h;
            m[(i, j)] = weight;
            m[(j, i)] = weight;
            used += 1;
        }
        if used != records {
            return Err(format!("{label} changed or has incomplete matrix coverage; refusing partial form"));
        }
        Ok((a, m))
    };
    let (left, metric) = read(&req.left)?;
    let (right, other_metric) = read(&req.right)?;
    if metric != other_metric {
        return Err("TRACK_MODE needs the same coordinate dimension and Gram metric on both sides; use a common chart first".into());
    }
    Ok(Snapshot { left, right, metric })
}

fn triangular(n: usize) -> usize {
    n * (n + 1) / 2
}

pub fn evaluate(req: &Request, input: Snapshot) -> Result<Vec<Record>, String> {
    let result = track(input.left, input.right, input.metric, req.options)
        .map_err(|error| format!("TRACK_MODE ({}, {}): {error}", req.left, req.right))?;
    let text = |s: &str| Value::Text(s.to_string());
    let int = |x: usize| Value::Integer(x as i64);
    let num = Value::Float;
    let status = match result.status {
        Status::Matched => "matched",
        Status::Ambiguous => "ambiguous",
        Status::Unresolved => "unresolved",
    };
    let mut summary = Record::from([
        ("kind".into(), text("summary")),
        ("method".into(), text("metric_whitened_principal_sines_v1")),
        ("scope".into(), text("numerical comparison of supplied finite operators in a caller-declared chart")),
        ("status".into(), text(status)),
        ("reason".into(), text(result.reason)),
        ("chart".into(), text(&req.chart)),
        ("operator".into(), text(&req.operator)),
        ("left_bundle".into(), text(&req.left)),
        ("right_bundle".into(), text(&req.right)),
        ("form_field".into(), text(&req.form)),
        ("metric_field".into(), text(&req.metric)),
        ("dimension".into(), int(result.left.values.len())),
        ("from_rank".into(), int(req.options.from_rank)),
        ("count".into(), int(req.options.count)),
        ("gap".into(), num(req.options.gap)),
        ("max_sin".into(), num(req.options.max_sin)),
        ("left_gap_cut".into(), num(result.left.gap_cut)),
        ("right_gap_cut".into(), num(result.right.gap_cut)),
        ("left_residual".into(), num(result.left.residual)),
        ("right_residual".into(), num(result.right.residual)),
        ("left_orthogonality".into(), num(result.left.orthogonality)),
        ("right_orthogonality".into(), num(result.right.orthogonality)),
        ("left_spectrum".into(), Value::Vector(result.left.values)),
        ("right_spectrum".into(), Value::Vector(result.right.values.clone())),
    ]);
    if let Some(i) = result.winner {
        let c = &result.candidates[i];
        summary.insert("target_start_rank".into(), int(c.start));
        summary.insert("rank_change".into(), Value::Integer(c.start as i64 - req.options.from_rank as i64));
        summary.insert("target_max_sine".into(), num(c.max_sine.expect("selected candidates have scores")));
    }
    let mut rows = vec![summary];
    for (i, c) in result.candidates.into_iter().enumerate() {
        let mut row = Record::from([
            ("kind".into(), text("candidate")),
            ("start_rank".into(), int(c.start)),
            ("end_rank_exclusive".into(), int(c.end)),
            ("eigenvalue_min".into(), num(result.right.values[c.start])),
            ("eigenvalue_max".into(), num(result.right.values[c.end - 1])),
            ("selected".into(), Value::Bool(result.winner == Some(i))),
        ]);
        if let Some((sines, worst)) = c.sines.zip(c.max_sine) {
            row.insert("principal_sines".into(), Value::Vector(sines));
            row.insert("max_sine".into(), num(worst));
        }
        rows.push(row);
    }
    for (side, basis) in [("reference", result.reference_basis), ("target", result.target_basis)] {
        if let Some(basis) = basis {
            for (column, vector) in basis.column_iter().enumerate() {
                rows.push(Record::from([
                    ("kind".into(), text("basis")),
                    ("side".into(), text(side)),
                    ("column".into(), int(column)),
                    ("coordinates".into(), Value::Vector(vector.iter().copied().collect())),
                ]));
            }
        }
    }
    Ok(rows)
}
