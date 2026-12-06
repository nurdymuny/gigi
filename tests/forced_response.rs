use gigi::response::{forced_response, response_trace, ForcedRequest, TraceRequest};
use serde_json::{json, Value};

fn close(actual: f64, expected: f64) {
    assert!(
        (actual - expected).abs() <= 2e-10 * expected.abs().max(1.0),
        "actual={actual}, expected={expected}"
    );
}
fn phase(name: &str, input: f64) -> Value {
    json!({"name":name,"duration":1.0,"a":[[-1.0]],"b":[[1.0]],"c":[[1.0]],"d":[[0.0]],"source":[0.0],"offset":[0.0],"inputs":[input],"export_rates":[1.0]})
}
fn request() -> Value {
    json!({"model_id":"planted-one-pool","model_revision":"fixture-v1","clock_origin":"loading-start","initial_state_source":"planted-zero","input_source":"planted-schedule","time_unit":"h",
        "states":[{"name":"retained","mass_unit":"mg_P"}],"inputs":[{"name":"feed","mass_unit":"mg_P","time_unit":"h"}],"outputs":[{"name":"inventory","mass_unit":"mg_P","denominator":"amount"}],
        "initial_state":[0.0],"phases":[phase("load",2.0),phase("flush",1.0)],"observation_times":[0.0,0.25,1.0,1.5,2.0]})
}
fn run(value: Value) -> Value {
    let req: ForcedRequest = serde_json::from_value(value).unwrap();
    let result = forced_response(&req);
    assert!(result.is_ok(), "valid fixture refused: {result:?}");
    result.unwrap()
}
fn number(v: &Value) -> f64 {
    v.as_f64().expect("real numeric response")
}

#[test]
fn unobserved_phase_boundary_preserves_inventory() {
    let mut r = request();
    r["observation_times"] = json!([0.0, 1.75, 2.0]);
    let result = run(r);
    let x1 = 2.0 * (1.0 - (-1.0_f64).exp());
    close(
        number(&result["samples"][1]["state"][0]),
        1.0 + (x1 - 1.0) * (-0.75_f64).exp(),
    );
    assert_eq!(result["samples"].as_array().unwrap().len(), 3);
}

#[test]
fn zero_phosphorus_remains_zero() {
    let mut r = request();
    for p in r["phases"].as_array_mut().unwrap() {
        p["inputs"] = json!([0.0]);
    }
    let result = run(r);
    for sample in result["samples"].as_array().unwrap() {
        close(number(&sample["state"][0]), 0.0);
    }
    close(number(&result["ledger"]["exported_mg_p"]), 0.0);
}

#[test]
fn tiny_undeclared_loss_is_not_tolerated() {
    let mut r = request();
    r["phases"][0]["a"] = json!([[-1e-18]]);
    r["phases"][0]["export_rates"] = json!([0.0]);
    let e = forced_response(&serde_json::from_value(r).unwrap()).unwrap_err();
    assert!(e.contains("a/export column"), "{e}");
}

#[test]
fn excessive_work_is_refused_without_shortening_clock() {
    let mut r = request();
    r["phases"][0]["a"] = json!([[-1e9]]);
    r["phases"][0]["export_rates"] = json!([1e9]);
    let e = forced_response(&serde_json::from_value(r).unwrap()).unwrap_err();
    assert!(e.contains("8192"), "{e}");
}

#[test]
fn malformed_dimensions_and_nonfinite_library_values_refused() {
    let mut r: ForcedRequest = serde_json::from_value(request()).unwrap();
    r.phases[0].c[0].clear();
    assert!(forced_response(&r).unwrap_err().contains("phase 'load' c"));
    r = serde_json::from_value(request()).unwrap();
    r.initial_state[0] = f64::NAN;
    assert!(forced_response(&r).unwrap_err().contains("finite"));
}

#[test]
fn loading_carries_state_on_real_nonuniform_clock() {
    let r = run(request());
    let samples = r["samples"].as_array().unwrap();
    assert_eq!(samples.len(), 5);
    let x1 = 2.0 * (1.0 - (-1.0_f64).exp());
    let x2 = 1.0 + (x1 - 1.0) * (-1.0_f64).exp();
    close(
        number(&samples[1]["state"][0]),
        2.0 * (1.0 - (-0.25_f64).exp()),
    );
    close(number(&samples[2]["state"][0]), x1);
    close(
        number(&samples[3]["state"][0]),
        1.0 + (x1 - 1.0) * (-0.5_f64).exp(),
    );
    close(number(&samples[4]["state"][0]), x2);
    close(number(&r["ledger"]["input_mg_p"]), 3.0);
    close(number(&r["ledger"]["exported_mg_p"]), 3.0 - x2);
    close(number(&r["ledger"]["balance_residual_mg_p"]), 0.0);
    assert_eq!(r["phases"].as_array().unwrap().len(), 2);
}

#[test]
fn singular_generator_integrates_forcing_and_source() {
    let mut v = request();
    v["phases"] = json!([phase("accumulate", 2.0)]);
    v["phases"][0]["a"] = json!([[0.0]]);
    v["phases"][0]["source"] = json!([0.5]);
    v["phases"][0]["export_rates"] = json!([0.0]);
    v["observation_times"] = json!([0.0, 0.1, 0.9, 1.0]);
    let r = run(v);
    close(number(&r["samples"][2]["state"][0]), 2.25);
    close(number(&r["ledger"]["remaining_mg_p"]), 2.5);
    close(number(&r["ledger"]["input_mg_p"]), 2.5);
    close(number(&r["ledger"]["exported_mg_p"]), 0.0);
}

#[test]
fn readout_and_right_continuous_feedthrough() {
    let mut v = request();
    for p in v["phases"].as_array_mut().unwrap() {
        p["c"] = json!([[3.0]]);
        p["d"] = json!([[2.0]]);
        p["offset"] = json!([0.5]);
    }
    let r = run(v);
    close(number(&r["samples"][0]["output"][0]), 4.5);
    close(
        number(&r["samples"][2]["output"][0]),
        6.0 * (1.0 - (-1.0_f64).exp()) + 2.5,
    );
    assert_eq!(r["samples"][2]["phase"], "flush");
    assert_eq!(r["samples"][4]["phase"], "flush");
}

fn cascade() -> Value {
    let mut v = request();
    v["states"] = json!([{"name":"aqueous","mass_unit":"mg_P"},{"name":"slow","mass_unit":"mg_P"}]);
    v["initial_state"] = json!([0.0, 1.0]);
    v["phases"] = json!([{"name":"release","duration":2.0,"a":[[-2.0,1.0],[0.0,-1.0]],"b":[[1.0],[0.0]],"c":[[1.0,0.0]],"d":[[0.0]],"source":[0.0,0.0],"offset":[0.0],"inputs":[0.0],"export_rates":[2.0,0.0]}]);
    v["observation_times"] = json!([0.0, 2.0_f64.ln(), 2.0]);
    v
}
#[test]
fn coupled_release_peak_and_exact_export() {
    let r = run(cascade());
    close(number(&r["samples"][1]["output"][0]), 0.25);
    close(
        number(&r["ledger"]["exported_mg_p"]),
        (1.0 - (-2.0_f64).exp()).powi(2),
    );
    close(
        number(&r["ledger"]["remaining_mg_p"]),
        2.0 * (-2.0_f64).exp() - (-4.0_f64).exp(),
    );
    close(number(&r["sampled_output_peaks"][0]["time"]), 2.0_f64.ln());
}

#[test]
fn mixed_mass_units_preserve_physical_response() {
    let base = run(cascade());
    let mut v = cascade();
    v["states"][0]["mass_unit"] = json!("ug_P");
    v["phases"][0]["a"] = json!([[-2.0, 1000.0], [0.0, -1.0]]);
    v["phases"][0]["b"] = json!([[1000.0], [0.0]]);
    v["phases"][0]["c"] = json!([[0.001, 0.0]]);
    let r = run(v);
    close(number(&r["samples"][1]["state"][0]), 250.0);
    close(
        number(&r["samples"][1]["output"][0]),
        number(&base["samples"][1]["output"][0]),
    );
    close(
        number(&r["ledger"]["exported_mg_p"]),
        number(&base["ledger"]["exported_mg_p"]),
    );
}

#[test]
fn seconds_and_hours_agree_with_input_flux_units() {
    let base = run(request());
    let mut v = request();
    v["time_unit"] = json!("s");
    v["observation_times"] = json!([0.0, 900.0, 3600.0, 5400.0, 7200.0]);
    for p in v["phases"].as_array_mut().unwrap() {
        p["duration"] = json!(3600.0);
        p["a"] = json!([[-1.0 / 3600.0]]);
        p["b"] = json!([[1.0 / 3600.0]]);
        p["export_rates"] = json!([1.0 / 3600.0]);
    }
    let r = run(v);
    close(
        number(&r["samples"][3]["state"][0]),
        number(&base["samples"][3]["state"][0]),
    );
    close(
        number(&r["ledger"]["exported_mg_p"]),
        number(&base["ledger"]["exported_mg_p"]),
    );
}

fn refuses(v: Value, message: &str) {
    let req: ForcedRequest = serde_json::from_value(v).unwrap();
    let result = forced_response(&req);
    assert!(result.is_err(), "invalid fixture accepted: {result:?}");
    assert!(
        result.unwrap_err().contains(message),
        "refusal must name {message}"
    );
}
#[test]
fn missing_export_is_structural_refusal() {
    let mut v = request();
    v["phases"][0]["export_rates"] = json!([0.0]);
    refuses(v, "column 0");
}
#[test]
fn input_allocation_must_conserve_declared_units() {
    let mut v = request();
    v["phases"][0]["b"] = json!([[2.0]]);
    refuses(v, "input column 0");
}
#[test]
fn negative_transfer_refused() {
    let mut v = cascade();
    v["phases"][0]["a"][0][1] = json!(-1.0);
    refuses(v, "off-diagonal");
}
#[test]
fn duplicate_and_incomplete_clocks_refused() {
    let mut v = request();
    v["observation_times"] = json!([0.0, 1.0, 1.0, 2.0]);
    refuses(v, "strictly increasing");
    let mut v = request();
    v["observation_times"] = json!([0.0, 1.0]);
    refuses(v, "horizon");
}
#[test]
fn unknown_fields_are_not_defaults() {
    let mut v = request();
    v["phases"][0]["exportRates"] = json!([1.0]);
    assert!(serde_json::from_value::<ForcedRequest>(v).is_err());
}
#[test]
fn request_identity_changes_when_model_changes() {
    let a = run(request());
    let mut v = request();
    v["model_revision"] = json!("v2");
    let b = run(v);
    assert_eq!(a["request_sha256"].as_str().unwrap().len(), 64);
    assert_ne!(a["request_sha256"], b["request_sha256"]);
}

fn trace(name: &str, times: Value, concentration: Value, flow: Value) -> Value {
    json!({"name":name,"source":"planted-record","clock_origin":"event-start","time_unit":"s","mass_unit":"mg_P","times":times,"concentration":concentration,"flow":flow})
}
fn traces() -> Value {
    json!({"left":trace("fast",json!([0.0,1.0,2.0,6.0]),json!([0.0,1.0,0.0,0.0]),json!([1.0,1.0,1.0,1.0])),"right":trace("slow",json!([0.0,3.0,6.0]),json!([0.0,1.0,0.0]),json!([1.0,1.0,1.0])),"window_seconds":[0.0,6.0],"max_gap_seconds":4.0,"interpolation":"linear"})
}
fn compare(v: Value) -> Value {
    let req: TraceRequest = serde_json::from_value(v).unwrap();
    let r = response_trace(&req);
    assert!(r.is_ok(), "valid traces refused: {r:?}");
    r.unwrap()
}
#[test]
fn equal_shapes_different_real_timing_have_different_mass() {
    let r = compare(traces());
    close(number(&r["left"]["exported_mg_p"]), 1.0);
    close(number(&r["right"]["exported_mg_p"]), 3.0);
    close(number(&r["left"]["mean_arrival_seconds"]), 1.0);
    close(number(&r["right"]["mean_arrival_seconds"]), 3.0);
    assert!(number(&r["concentration_rmse_mg_l"]) > 0.1);
}
#[test]
fn integrates_product_of_linear_concentration_and_flow() {
    let t = trace(
        "ramp",
        json!([0.0, 0.3, 1.0]),
        json!([0.0, 0.3, 1.0]),
        json!([0.0, 0.3, 1.0]),
    );
    let r = compare(
        json!({"left":t,"right":t,"window_seconds":[0.0,1.0],"max_gap_seconds":1.0,"interpolation":"linear"}),
    );
    close(number(&r["left"]["exported_mg_p"]), 1.0 / 3.0);
    close(number(&r["left"]["mean_arrival_seconds"]), 0.75);
    close(number(&r["concentration_rmse_mg_l"]), 0.0);
}
#[test]
fn trace_units_convert_time_mass_and_flow_together() {
    let mut v = traces();
    v["right"] = v["left"].clone();
    v["right"]["time_unit"] = json!("min");
    v["right"]["mass_unit"] = json!("ug_P");
    v["right"]["times"] = json!([0.0, 1.0 / 60.0, 2.0 / 60.0, 0.1]);
    v["right"]["concentration"] = json!([0.0, 1000.0, 0.0, 0.0]);
    v["right"]["flow"] = json!([60.0, 60.0, 60.0, 60.0]);
    let r = compare(v);
    close(number(&r["right"]["exported_mg_p"]), 1.0);
    close(number(&r["concentration_rmse_mg_l"]), 0.0);
}
#[test]
fn traces_refuse_gaps_extrapolation_and_clock_mismatch() {
    for (field, value, reason) in [
        ("max_gap_seconds", json!(1.0), "gap"),
        ("window_seconds", json!([0.0, 7.0]), "cover"),
        ("interpolation", json!("warp"), "linear"),
    ] {
        let mut v = traces();
        v[field] = value;
        let req: TraceRequest = serde_json::from_value(v).unwrap();
        let r = response_trace(&req);
        assert!(r.is_err());
        assert!(r.unwrap_err().contains(reason));
    }
    let mut v = traces();
    v["right"]["clock_origin"] = json!("unknown-start");
    let r = response_trace(&serde_json::from_value(v).unwrap());
    assert!(r.is_err());
    assert!(r.unwrap_err().contains("clock_origin"));
}

#[test]
fn trace_partial_window_uses_physical_edges() {
    let t = trace(
        "ramp",
        json!([0.0, 1.0]),
        json!([0.0, 1.0]),
        json!([0.0, 1.0]),
    );
    let r = compare(
        json!({"left":t,"right":t,"window_seconds":[0.25,0.75],"max_gap_seconds":1.0,"interpolation":"linear"}),
    );
    close(
        number(&r["left"]["exported_mg_p"]),
        (0.75_f64.powi(3) - 0.25_f64.powi(3)) / 3.0,
    );
    assert!(r["left"]["observed_sample_peak"].is_null());
    close(
        number(&r["left"]["interpolated_curve_peak"]["concentration_mg_l"]),
        0.75,
    );
    assert_eq!(r["left"]["outside_window_seconds"], json!([0.25, 0.25]));
}

#[test]
fn zero_flow_has_no_arrival_time() {
    let mut v = traces();
    v["left"]["flow"] = json!([0.0, 0.0, 0.0, 0.0]);
    let r = compare(v);
    close(number(&r["left"]["exported_mg_p"]), 0.0);
    assert!(r["left"]["mean_arrival_seconds"].is_null());
}

#[test]
fn trace_requires_real_clock_nonnegative_values_and_complete_fields() {
    for (field, value, reason) in [
        ("times", json!([0.0, 1.0, 1.0, 6.0]), "strictly increasing"),
        ("concentration", json!([0.0, -1.0, 0.0, 0.0]), "nonnegative"),
        ("flow", json!([1.0, 1.0]), "entries"),
    ] {
        let mut v = traces();
        v["left"][field] = value;
        let req: TraceRequest = serde_json::from_value(v).unwrap();
        let e = response_trace(&req).unwrap_err();
        assert!(e.contains(reason), "{e}");
    }
    let mut v = traces();
    v["left"].as_object_mut().unwrap().remove("flow");
    assert!(serde_json::from_value::<TraceRequest>(v).is_err());
}
