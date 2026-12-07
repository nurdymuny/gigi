use gigi::voracity::execute;
use serde_json::{json, Value};
use std::path::Path;

fn call(root: &Path, action: &str, body: Value) -> Value {
    let response=execute(root, "owner", action, &body);
    assert!(response.is_ok());
    response.unwrap()
}
fn prepare(root: &Path) -> Value {
    let e = 0.12_f64;
    let s = (1.0 + e*e).sqrt();
    call(root, "prepare", json!({"dictionary":[[e/s,-e/s,0.8,0.8],[0.,0.,0.6,0.],[0.,0.,0.,0.6],[1./s,1./s,0.,0.],[0.,0.,0.,0.]]}))
}
fn setup(root: &Path) -> (Value, Value) {
    let f=prepare(root);
    let b=call(root,"project",json!({"frame":f["frame"],"observations":[[1.,0.,0.,0.,0.25],[1.,0.,0.,0.,0.]],"noise_bounds":[0.,0.]}));
    (f,b)
}
#[test]
fn recovery_compact_batch_and_restart() {
    let dir=tempfile::tempdir().unwrap();
    let (f,b)=setup(dir.path());
    let request=json!({"frame":f["frame"],"batch":b["batch"],"budget":2});
    let a=call(dir.path(),"query",request.clone());
    assert_eq!(a["results"][0]["support"],json!([0,1]));
    assert!((a["results"][0]["loss"].as_f64().unwrap()-0.0625).abs()<1e-10);
    assert!(a["results"][0].get("prediction").is_none());
    assert!(a["results"][0].get("trace").is_none());
    gigi::voracity::clear_cache();
    // Reopen the exact saved frame; subprocess restart is also checked over HTTP.
    let again=call(dir.path(),"query",request.clone());
    assert_eq!(a,again);
    let mut detailed=request;
    detailed["detail"]=json!(true);
    let detail=call(dir.path(),"query",detailed);
    assert_eq!(detail["results"][0]["prediction"].as_array().unwrap().len(),5);
    assert_eq!(detail["results"][0]["support"],a["results"][0]["support"]);
    let mut baseline=json!({"frame":f["frame"],"batch":b["batch"],"budget":2,"method":"forward_swap"});
    let plain=call(dir.path(),"query",baseline.clone());
    assert_eq!(plain["results"][0]["support"],json!([2,3]));
    baseline["method"]=json!("v2"); baseline["kernel"]=json!("refactor");
    let slow=call(dir.path(),"query",baseline);
    assert_eq!(slow["results"][0]["support"],a["results"][0]["support"]);
    assert!(a["results"][0]["work"]["qr_deletions"].as_u64().unwrap()>0);
    assert_eq!(a["results"][0]["work"]["backward_factorizations"],0);
    assert!(slow["results"][0]["work"]["backward_factorizations"].as_u64().unwrap()>0);
}
#[test]
fn disk_corruption_and_failed_write_are_not_acknowledged() {
    let dir=tempfile::tempdir().unwrap();let (f,b)=setup(dir.path());
    let path=std::fs::read_dir(dir.path().join("voracity-v1")).unwrap().map(|e|e.unwrap().path()).find(|p|p.to_string_lossy().contains(b["batch"].as_str().unwrap())).unwrap();
    let original=std::fs::read(&path).unwrap();let mut data: Value=serde_json::from_slice(&original).unwrap();data["observations"][0]["perpendicular"]=json!(999.);
    std::fs::write(&path,serde_json::to_vec(&data).unwrap()).unwrap();gigi::voracity::clear_cache();
    let rejected=execute(dir.path(),"owner","query",&json!({"frame":f["frame"],"batch":b["batch"],"budget":2}));
    assert!(rejected.is_err());
    let e=rejected.unwrap_err();
    assert!(e.contains("checksum"));
    std::fs::write(&path,original).unwrap();
    assert_eq!(call(dir.path(),"query",json!({"frame":f["frame"],"batch":b["batch"],"budget":2}))["results"][0]["support"],json!([0,1]));
    let bad=tempfile::tempdir().unwrap();std::fs::write(bad.path().join("voracity-v1"),b"occupied").unwrap();
    assert!(execute(bad.path(),"owner","prepare",&json!({"dictionary":[[1.]]})).is_err());
    assert_eq!(std::fs::read(bad.path().join("voracity-v1")).unwrap(),b"occupied");
}
#[test]
fn failed_batch_has_no_partial_commit_and_frame_binding() {
    let dir=tempfile::tempdir().unwrap(); let (f,b)=setup(dir.path());
    let count=std::fs::read_dir(dir.path().join("voracity-v1")).unwrap().count();
    assert!(execute(dir.path(),"owner","project",&json!({"frame":f["frame"],"observations":[[1.,0.,0.,0.,0.],[1.,2.]]})).is_err());
    assert_eq!(std::fs::read_dir(dir.path().join("voracity-v1")).unwrap().count(),count);
    let other=call(dir.path(),"prepare",json!({"dictionary":[[1.,0.,0.,0.],[0.,1.,0.,0.],[0.,0.,1.,0.],[0.,0.,0.,1.],[0.,0.,0.,0.]]}));
    let rejected=execute(dir.path(),"owner","query",&json!({"frame":other["frame"],"batch":b["batch"],"budget":2}));
    assert!(rejected.is_err());
    let error=rejected.unwrap_err();
    assert!(error.contains("different frame"));
    assert!(execute(dir.path(),"other-tenant","query",&json!({"frame":f["frame"],"batch":b["batch"],"budget":2})).is_err());
}
#[test]
fn invalid_inputs_refuse_before_writes() {
    let dir=tempfile::tempdir().unwrap();
    for d in [json!([]),json!([[1.,0.],[0.]]),json!([[2.,0.],[0.,1.]])] {
        assert!(execute(dir.path(),"owner","prepare",&json!({"dictionary":d})).is_err());
    }
    assert!(execute(dir.path(),"owner","prepare",&json!({"dictionary":[[1.]],"typo":true})).is_err());
    assert!(execute(dir.path(),"owner","query",&json!({"frame":"../escape","batch":"x","budget":2})).is_err());
}
#[test]
fn zero_budget_preserves_energy_and_batches_match_individual_projection() {
    let dir=tempfile::tempdir().unwrap();let (f,b)=setup(dir.path());
    let zero=call(dir.path(),"query",json!({"frame":f["frame"],"batch":b["batch"],"budget":0}));
    assert_eq!(zero["results"][0]["support"],json!([]));
    assert!((zero["results"][0]["loss"].as_f64().unwrap()-1.0625).abs()<1e-12);
    let together=call(dir.path(),"query",json!({"frame":f["frame"],"batch":b["batch"],"budget":2}));
    for (i,y) in [json!([1.,0.,0.,0.,0.25]),json!([1.,0.,0.,0.,0.])].iter().enumerate() {
        let one=call(dir.path(),"project",json!({"frame":f["frame"],"observations":[y]}));
        let result=call(dir.path(),"query",json!({"frame":f["frame"],"batch":one["batch"],"budget":2}));
        assert_eq!(result["results"][0],together["results"][i]);
    }
}
#[test]
fn rank_condition_and_wide_refusals_preserve_fallback() {
    let dir=tempfile::tempdir().unwrap();
    for (d,y,reason) in [
        (json!([[1.,1.],[0.,0.],[0.,0.]]),json!([1.,0.,0.]),"refused_rank_deficient"),
        (json!([[1.,1.],[0.,1e-8],[0.,0.]]),json!([0.,1.,0.]),"refused_condition_limit"),
        (json!([[1.,0.,0.6],[0.,1.,0.8]]),json!([1.,0.2]),"refused_wide_dictionary")
    ] {
        let f=call(dir.path(),"prepare",json!({"dictionary":d}));
        let b=call(dir.path(),"project",json!({"frame":f["frame"],"observations":[y]}));
        let a=call(dir.path(),"query",json!({"frame":f["frame"],"batch":b["batch"],"budget":1}));
        assert_eq!(a["results"][0]["backward_status"],reason);
        assert!(a["results"][0]["loss"].is_number());
    }
}
