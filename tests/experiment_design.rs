use gigi::experiment_design::{recommend, DesignRequest};
use serde_json::{json, Value};
fn fixture() -> DesignRequest {
    let particles = vec![
        json!({"id":"a0","model_id":"A","weight":0.25}),
        json!({"id":"a1","model_id":"A","weight":0.25}),
        json!({"id":"b0","model_id":"B","weight":0.25}),
        json!({"id":"b1","model_id":"B","weight":0.25}),
    ];
    let experiment = |id: &str, table: Value| {
        json!({"id":id,"description":id,"measurement_unit":"category","cost":1,
        "available":true,"outcomes":["low","high"],"likelihoods":table})
    };
    serde_json::from_value(
        json!({"evidence_revision":"planted-v1","state_definition":"shared nuisance bit per model",
        "cost_unit":"assay","budget":2,"max_batch_size":2,"min_information_bits":1e-6,
        "resolution_probability":0.95,"min_predictive_probability":1e-8,"particles":particles,
        "experiments":[experiment("x",json!([[0.95,0.05],[0.05,0.95],[0.95,0.05],[0.05,0.95]])),
                       experiment("y",json!([[0.95,0.05],[0.05,0.95],[0.05,0.95],[0.95,0.05]])),
                       experiment("z",json!([[0.7,0.3],[0.7,0.3],[0.3,0.7],[0.3,0.7]]))],
        "observations":[]}),
    )
    .unwrap()
}
fn ids(r: &Value) -> Vec<String> {
    r["recommended_batch"]
        .as_array()
        .unwrap()
        .iter()
        .map(|x| x["id"].as_str().unwrap().to_string())
        .collect()
}
#[test]
fn joint_complementarity() {
    let r = recommend(&fixture()).unwrap();
    assert_eq!(ids(&r), vec!["x", "y"]);
    assert!(r["expected_model_information_bits"].as_f64().unwrap() > 0.5);
}
#[test]
fn nuisance_is_not_model_information() {
    let mut q = fixture();
    q.experiments.truncate(1);
    let r = recommend(&q).unwrap();
    assert_eq!(r["status"], "unresolved");
    assert!(ids(&r).is_empty());
    assert!(r["expected_model_information_bits"].as_f64().unwrap() < 1e-12);
}
#[test]
fn budget_is_binding() {
    let mut q = fixture();
    q.experiments[2].cost = 3;
    q.experiments[2].likelihoods =
        Some(vec![vec![1., 0.], vec![1., 0.], vec![0., 1.], vec![0., 1.]]);
    let r = recommend(&q).unwrap();
    assert_eq!(ids(&r), vec!["x", "y"]);
    assert_eq!(r["recommended_cost"], 2);
}
#[test]
fn unavailable_is_not_recommended() {
    let mut q = fixture();
    q.experiments[2].available = false;
    q.experiments[2].unavailable_reason = Some("not available in this lab".into());
    q.experiments[2].likelihoods =
        Some(vec![vec![1., 0.], vec![1., 0.], vec![0., 1.], vec![0., 1.]]);
    assert_eq!(ids(&recommend(&q).unwrap()), vec!["x", "y"]);
}
#[test]
fn posterior_uses_the_observation() {
    let mut q = fixture();
    q.observations =
        serde_json::from_value(json!([{"experiment_id":"z","outcome":"high"}])).unwrap();
    let r = recommend(&q).unwrap();
    assert!((r["posterior_models"]["B"].as_f64().unwrap() - 0.7).abs() < 1e-12);
    assert_eq!(r["spent_cost"], 1);
    assert!(r["excluded"]
        .as_array()
        .unwrap()
        .iter()
        .any(|x| x["id"] == "z" && x["reason"] == "already_observed"));
}
#[test]
fn practical_information_floor() {
    let mut q = fixture();
    q.min_information_bits = 0.9;
    let r = recommend(&q).unwrap();
    assert_eq!(r["status"], "unresolved");
    assert!(ids(&r).is_empty());
    assert!(r["expected_model_information_bits"].as_f64().unwrap() > 0.5);
}
#[test]
fn unsupported_outcome_cannot_certify() {
    let mut q = fixture();
    q.min_predictive_probability = 1e-6;
    q.experiments[2].likelihoods = Some(vec![
        vec![1e-9, 1. - 1e-9],
        vec![1e-9, 1. - 1e-9],
        vec![0., 1.],
        vec![0., 1.],
    ]);
    q.observations =
        serde_json::from_value(json!([{"experiment_id":"z","outcome":"low"}])).unwrap();
    let r = recommend(&q).unwrap();
    assert_eq!(r["status"], "unsupported_observation");
    assert!(ids(&r).is_empty());
    assert_eq!(r["posterior_models"]["A"], 0.5);
}
#[test]
fn missing_prediction_is_visible() {
    let mut q = fixture();
    q.experiments[1].likelihoods = None;
    let r = recommend(&q).unwrap();
    assert_eq!(ids(&r), vec!["z"]);
    assert!(r["excluded"]
        .as_array()
        .unwrap()
        .iter()
        .any(|x| x["id"] == "y" && x["reason"] == "predictive_evidence_unmeasured"));
}
#[test]
fn unknown_keys_and_invalid_probabilities_refuse() {
    let mut v = serde_json::to_value(fixture()).unwrap();
    v["budegt"] = json!(2);
    assert!(serde_json::from_value::<DesignRequest>(v).is_err());
    let mut q = fixture();
    q.experiments[0].likelihoods.as_mut().unwrap()[0][0] = 0.5;
    assert!(recommend(&q).unwrap_err().contains("summing to one"));
}
#[test]
fn duplicate_observations_refuse() {
    let mut q = fixture();
    q.observations = serde_json::from_value(
        json!([{"experiment_id":"z","outcome":"high"},{"experiment_id":"z","outcome":"high"}]),
    )
    .unwrap();
    assert!(recommend(&q).unwrap_err().contains("repeat"));
}
#[test]
fn exhausted_budget_is_not_a_solution() {
    let mut q = fixture();
    q.budget = 0;
    let r = recommend(&q).unwrap();
    assert_eq!(r["status"], "unresolved");
    assert!(ids(&r).is_empty());
    assert_eq!(r["reason"], "no supported affordable unobserved batch");
}
#[test]
fn bounded_search_refuses_instead_of_truncating() {
    let mut q = fixture();
    let e = q.experiments[2].clone();
    q.experiments.clear();
    for i in 0..24 {
        let mut x = e.clone();
        x.id = format!("e{i:02}");
        q.experiments.push(x);
    }
    q.budget = 4;
    q.max_batch_size = 4;
    assert!(recommend(&q).unwrap_err().contains("search exceeds"));
}

#[test]
fn voracity_sees_complementary_geometry() {
    let mut q = fixture();
    q.strategy = gigi::experiment_design::Strategy::Voracity;
    let r = recommend(&q).unwrap();
    assert_eq!(ids(&r), vec!["x", "y"]);
    let expected = 0.5 * (1.0 - 2.0 * (0.095_f64 * 0.905).sqrt());
    assert!((r["geometry"]["spread"].as_f64().unwrap() - expected).abs() < 1e-12);
    assert_eq!(r["search"]["method"], "voracity");
}
#[test]
fn voracity_replans_after_calibration() {
    let mut q = fixture();
    q.strategy = gigi::experiment_design::Strategy::Voracity;
    q.max_batch_size = 1;
    q.experiments[0].likelihoods =
        Some(vec![vec![1., 0.], vec![0., 1.], vec![1., 0.], vec![0., 1.]]);
    q.experiments[1].likelihoods = Some(vec![
        vec![0.95, 0.05],
        vec![0.5, 0.5],
        vec![0.05, 0.95],
        vec![0.5, 0.5],
    ]);
    q.experiments[2].likelihoods = Some(vec![
        vec![0.5, 0.5],
        vec![0.95, 0.05],
        vec![0.5, 0.5],
        vec![0.05, 0.95],
    ]);
    for (outcome, expected) in [("low", "y"), ("high", "z")] {
        q.observations =
            serde_json::from_value(json!([{"experiment_id":"x","outcome":outcome}])).unwrap();
        assert_eq!(ids(&recommend(&q).unwrap()), vec![expected]);
    }
}
