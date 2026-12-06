#![cfg(feature = "kahler")]
use gigi::geometry::{solve_constraints, Constraint, FieldOp, SudokuConfig, SudokuRequest, SudokuVerdict};
use gigi::types::{Record, Value};

fn request() -> SudokuRequest {
    SudokuRequest { constraints: vec![
        Constraint::Field { field: "yield".into(), op: FieldOp::Ge(1.0), hard: true },
        Constraint::Field { field: "leak".into(), op: FieldOp::Le(0.1), hard: true },
    ], expansion: Some(gigi::geometry::ExpansionConfig { allowed: true, max_constraint_relaxations: 1 }),
        ..Default::default() }
}
fn row(y: Option<Value>, l: Option<Value>) -> Record {
    let mut r = Record::new();
    if let Some(v) = y { r.insert("yield".into(), v); }
    if let Some(v) = l { r.insert("leak".into(), v); }
    r
}
fn solve(rows: Vec<Record>) -> gigi::geometry::SudokuResponse {
    solve_constraints(rows, &request(), &SudokuConfig::default()).unwrap()
}

#[test]
fn missing_evidence_cannot_be_failure_solution_or_relaxation() {
    for y in [None, Some(Value::Null), Some(Value::Float(f64::NAN)), Some(Value::Text("NR".into()))] {
        let r = solve(vec![row(y, Some(Value::Float(0.0)))]);
        assert_eq!(r.verdict, SudokuVerdict::Unknown);
        assert_eq!(r.coverage, 1.0);
        assert_eq!(format!("{:?}", r.evidence[0].status), "Unmeasured");
        assert_eq!(format!("{:?}", r.evidence[0].fields[0].status), "Unmeasured");
        assert!(r.solutions.is_empty());
        assert!(r.near_misses.is_empty());
        assert!(r.pareto_near_misses.is_empty());
        assert!(r.relaxations.is_empty());
        assert!(r.expanded.is_none());
        assert!(r.gamma_trichotomy.is_none());
    }
}

#[test]
fn known_failure_dominates_unknown_but_cannot_be_relaxed_into_solution() {
    let r = solve(vec![row(None, Some(Value::Float(0.5)))]);
    assert_eq!(r.verdict, SudokuVerdict::Unsat);
    assert_eq!(format!("{:?}", r.evidence[0].status), "Failed");
    assert_eq!(format!("{:?}", r.evidence[0].fields[0].status), "Unmeasured");
    assert_eq!(format!("{:?}", r.evidence[0].fields[1].status), "Failed");
    assert!(r.near_misses.is_empty());
    assert!(r.relaxations.is_empty());
    assert!(r.expanded.as_ref().unwrap().solutions.is_empty());
}

#[test]
fn valid_zero_is_measured_and_incomplete_candidates_do_not_change_ranking() {
    let good = row(Some(Value::Float(2.0)), Some(Value::Float(0.0)));
    let failed = row(Some(Value::Float(0.2)), Some(Value::Float(0.0)));
    let r = solve(vec![good.clone(), failed, row(None, None)]);
    assert_eq!(r.verdict, SudokuVerdict::Sat);
    assert_eq!(r.solutions.len(), 1);
    assert_eq!(r.solutions[0].record, good);
    assert_eq!(r.near_misses.len(), 1);
    assert_eq!(r.evidence.len(), 3);
    assert_eq!(format!("{:?}", r.evidence[0].fields[1].status), "Satisfied");
    assert_eq!(format!("{:?}", r.evidence[1].status), "Failed");
    assert_eq!(format!("{:?}", r.evidence[2].status), "Unmeasured");
    let mut req = request(); req.max_options = 0;
    assert_eq!(solve_constraints(vec![good], &req, &SudokuConfig::default()).unwrap().verdict, SudokuVerdict::Sat);
}

#[test]
fn unresolved_candidate_blocks_global_unsat_and_expansion() {
    let r = solve(vec![row(Some(Value::Float(0.2)), Some(Value::Float(0.0))), row(None, None)]);
    assert_eq!(r.verdict, SudokuVerdict::Unknown);
    assert_eq!(r.near_misses.len(), 1);
    assert!(r.expanded.is_none());
}
