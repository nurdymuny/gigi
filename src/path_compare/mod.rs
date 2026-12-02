mod math;

use crate::engine::Engine;
use crate::types::{FieldType, Record, Value};
use math::{compare, valid_number, Sample, Verdict, MAX_DIMENSIONS, MAX_SAMPLES};

#[derive(Clone, Debug, PartialEq)]
pub struct Request {
    pub left: String,
    pub right: String,
    pub fields: Vec<String>,
    pub clock: String,
    pub chart: String,
    pub unit: String,
    pub clock_unit: String,
    pub tolerance: f64,
    pub max_gap: f64,
}

pub struct Snapshot {
    left: Vec<Sample>,
    right: Vec<Sample>,
}

pub fn snapshot(engine: &Engine, req: &Request) -> Result<Snapshot, String> {
    if !(2..=MAX_DIMENSIONS).contains(&req.fields.len()) {
        return Err(format!(
            "COMPARE_PATHS ON requires 2..={MAX_DIMENSIONS} coordinate fields"
        ));
    }
    for (i, field) in req.fields.iter().enumerate() {
        if field == &req.clock || req.fields[..i].contains(field) {
            return Err(format!(
                "COMPARE_PATHS coordinate fields and clock must be distinct; repeated '{field}'"
            ));
        }
    }
    let read = |name: &str| -> Result<Vec<Sample>, String> {
        let store = engine
            .bundle(name)
            .ok_or_else(|| format!("No bundle: {name}"))?;
        let schema = store.schema();
        let n = store.len();
        if !(2..=MAX_SAMPLES).contains(&n) {
            return Err(format!("COMPARE_PATHS bundle '{name}' needs 2..={MAX_SAMPLES} records, got {n}; select a smaller contiguous trace explicitly"));
        }
        for (field, unit) in req
            .fields
            .iter()
            .map(|f| (f, &req.unit))
            .chain(std::iter::once((&req.clock, &req.clock_unit)))
        {
            let fiber = schema.fiber_fields.iter().position(|f| f.name == *field);
            let def = schema.base_fields.iter().chain(&schema.fiber_fields)
                .find(|f| f.name == *field)
                .ok_or_else(|| format!("COMPARE_PATHS bundle '{name}' has no field '{field}'; use the same declared measurement on both sides"))?;
            if def.field_type != FieldType::Numeric || def.default != Value::Null {
                return Err(format!("COMPARE_PATHS bundle '{name}' field '{field}' must be numeric with no default; supply original measurements"));
            }
            let transformed = fiber
                .and_then(|i| schema.gauge_key.as_ref()?.transforms.get(i))
                .is_some_and(|t| !matches!(t, crate::crypto::FieldTransform::Identity));
            if def.encryption.is_encrypted() || transformed {
                return Err(format!("COMPARE_PATHS bundle '{name}' field '{field}' is encrypted or transformed; use clear coordinates in the declared chart"));
            }
            if let Some(declared) = def.unit.as_ref().filter(|u| *u != unit) {
                return Err(format!("COMPARE_PATHS bundle '{name}' field '{field}' declares unit '{declared}', not requested unit '{unit}'; convert both traces before comparing"));
            }
        }
        let value = |row: &Record, field: &str| -> Result<f64, String> {
            let number = match row.get(field) {
                Some(Value::Float(x)) => Some(*x),
                Some(Value::Integer(x)) if (*x as f64) as i128 == i128::from(*x) => Some(*x as f64),
                _ => None,
            };
            number.filter(|x| valid_number(*x)).ok_or_else(|| format!(
                "COMPARE_PATHS bundle '{name}' has a missing or invalid measurement in '{field}'; require finite binary64 and exactly representable integers with absolute values <= 1e100"
            ))
        };
        let mut samples = Vec::with_capacity(n);
        for row in store.records().take(MAX_SAMPLES + 1) {
            let clock = value(&row, &req.clock)?;
            let point = req
                .fields
                .iter()
                .map(|field| value(&row, field))
                .collect::<Result<_, _>>()?;
            samples.push(Sample { clock, point });
        }
        if samples.len() != n || samples.len() > MAX_SAMPLES {
            return Err(format!("COMPARE_PATHS bundle '{name}' record coverage is inconsistent; refusing partial trace"));
        }
        Ok(samples)
    };
    Ok(Snapshot {
        left: read(&req.left)?,
        right: read(&req.right)?,
    })
}

pub fn evaluate(req: &Request, snapshot: Snapshot) -> Result<Vec<Record>, String> {
    let result = compare(snapshot.left, snapshot.right, req.tolerance, req.max_gap)
        .map_err(|error| format!("COMPARE_PATHS ({}, {}): {error}", req.left, req.right))?;
    let text = |s: &str| Value::Text(s.to_string());
    let index = |n: usize| Value::Integer(n as i64);
    let number = Value::Float;
    let verdict = match result.verdict {
        Verdict::WithinTolerance => "within_tolerance",
        Verdict::Different => "different",
        Verdict::Unresolved => "unresolved",
    };
    let left_origin = result.left[0].clock;
    let right_origin = result.right[0].clock;
    let summary = Record::from([
        ("kind".into(), text("summary")),
        (
            "method".into(),
            text("euclidean_discrete_frechet_polyline_bounds_v1"),
        ),
        ("verdict".into(), text(verdict)),
        ("left_bundle".into(), text(&req.left)),
        ("right_bundle".into(), text(&req.right)),
        ("clock_field".into(), text(&req.clock)),
        ("coordinate_fields".into(), text(&req.fields.join(","))),
        ("chart".into(), text(&req.chart)),
        ("unit".into(), text(&req.unit)),
        ("clock_unit".into(), text(&req.clock_unit)),
        ("left_count".into(), index(result.left.len())),
        ("right_count".into(), index(result.right.len())),
        ("tolerance".into(), number(req.tolerance)),
        ("max_gap".into(), number(req.max_gap)),
        ("left_max_gap".into(), number(result.left_max_gap)),
        ("right_max_gap".into(), number(result.right_max_gap)),
        (
            "left_duration".into(),
            number(result.left.last().unwrap().clock - left_origin),
        ),
        (
            "right_duration".into(),
            number(result.right.last().unwrap().clock - right_origin),
        ),
        ("discrete_lower".into(), number(result.discrete.lower)),
        ("discrete_upper".into(), number(result.discrete.upper)),
        ("polyline_lower".into(), number(result.polyline.lower)),
        ("polyline_upper".into(), number(result.polyline.upper)),
        ("edge_upper".into(), number(result.edge_upper)),
        ("bottleneck_step".into(), index(result.bottleneck_step)),
        ("witness_count".into(), index(result.witness.len())),
        (
            "scope".into(),
            text("bounds apply to observed polylines; chart and units provided by caller"),
        ),
    ]);
    let mut rows = Vec::with_capacity(1 + result.witness.len());
    rows.push(summary);
    for (step, (i, j, distance)) in result.witness.into_iter().enumerate() {
        let left = &result.left[i];
        let right = &result.right[j];
        rows.push(Record::from([
            ("kind".into(), text("match")),
            ("step".into(), index(step)),
            ("left_index".into(), index(i)),
            ("right_index".into(), index(j)),
            ("left_clock".into(), number(left.clock)),
            ("right_clock".into(), number(right.clock)),
            ("left_elapsed".into(), number(left.clock - left_origin)),
            ("right_elapsed".into(), number(right.clock - right_origin)),
            ("left_point".into(), Value::Vector(left.point.clone())),
            ("right_point".into(), Value::Vector(right.point.clone())),
            ("distance_lower".into(), number(distance.lower)),
            ("distance_upper".into(), number(distance.upper)),
        ]));
    }
    Ok(rows)
}
