use serde_json::{json,Value};
use gigi::voracity::execute;
#[test]
fn noisy_forward_candidate_is_retained_when_backward_is_worse() {
    let fixtures: Value=serde_json::from_str(include_str!("fixtures/voracity/reference.json")).unwrap();
    let case=fixtures["cases"].as_array().unwrap().iter().find(|c|c["name"]=="coherent_1").unwrap();
    let dir=tempfile::tempdir().unwrap();
    let call=|action:&str,v:Value|execute(dir.path(),"reference",action,&v).unwrap();
    let f=call("prepare",json!({"dictionary":case["dictionary"]}));
    let b=call("project",json!({"frame":f["frame"],"observations":[case["observation"]]}));
    let result=call("query",json!({"frame":f["frame"],"batch":b["batch"],"budget":case["budget"],"method":"hybrid"}));
    assert_eq!(result["results"][0]["support"],case["expected"]["forward"]["support"]);
    assert!(result["results"][0]["loss"].as_f64().unwrap()<case["expected"]["backward"]["loss"].as_f64().unwrap()-0.001);
}
#[test]
fn unchanged_archived_cohort_and_noisy_controls_match_python() {
    let fixtures: Value=serde_json::from_str(include_str!("fixtures/voracity/reference.json")).unwrap();
    let cases=fixtures["cases"].as_array().unwrap();
    assert_eq!(cases.len(),146);
    assert_eq!(cases.iter().filter(|c|c["kind"]=="archived").count(),140);
    let dir=tempfile::tempdir().unwrap();
    for case in cases {
        let expected=case["expected"].as_object().unwrap();
        assert_eq!(expected.len(),5);
        for method in ["forward","forward_swap","backward","hybrid","v2"] {assert!(expected.contains_key(method));}
        let call=|action:&str,v:Value|execute(dir.path(),"reference",action,&v).unwrap();
        let f=call("prepare",json!({"dictionary":case["dictionary"]}));
        let b=call("project",json!({"frame":f["frame"],"observations":[case["observation"]],"noise_bounds":[case["noise"]]}));
        let request=json!({"frame":f["frame"],"batch":b["batch"],"budget":case["budget"],"detail":true});
        let before=call("query",request.clone());
        gigi::voracity::clear_cache();
        let after=call("query",request);
        assert_eq!(before,after,"restart must preserve exact coordinates: {}",case["name"]);
        for kernel in ["refactor","updated"] {for (method,expected) in case["expected"].as_object().unwrap() {
            let a=call("query",json!({"frame":f["frame"],"batch":b["batch"],"budget":case["budget"],"method":method,"kernel":kernel,"detail":true}));
            let result=&a["results"][0];
            assert_eq!(result["support"],expected["support"],"{} {method} {kernel}",case["name"]);
            assert_eq!(result["backward_status"],expected["backward_status"]);
            assert_eq!(result["swap_status"],expected["swap_status"]);
            assert_eq!(result["selected_branch"],expected["selected_branch"]);
            assert!((result["loss"].as_f64().unwrap()-expected["loss"].as_f64().unwrap()).abs()<1e-9,"{} {method} {kernel}",case["name"]);
            assert_eq!(result["coefficients"].as_array().unwrap().len(),expected["coefficients"].as_array().unwrap().len());
            for (a,b) in result["coefficients"].as_array().unwrap().iter().zip(expected["coefficients"].as_array().unwrap()) {assert!((a.as_f64().unwrap()-b.as_f64().unwrap()).abs()<1e-7);}
        }}
    }
}
