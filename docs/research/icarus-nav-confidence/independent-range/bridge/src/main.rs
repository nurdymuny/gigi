//! Exact integer geometry for the registered independent-range adapter.
//! The position and ranges are in centimeters; no simulator truth is accepted.
use serde::{Deserialize, Serialize};
use std::io::{self, BufRead};

const X0: i64 = -2000;
const X1: i64 = 12000;
const Y0: i64 = -3000;
const Y1: i64 = 3000;
const EPS: i64 = 10;
const LIMIT: i64 = 100_000; // checked envelope, 1 km in each coordinate/range

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Input {
    p_cm: Option<[i64; 2]>,
    ranges_cm: [Option<i64>; 4],
    independent: bool,
    age_us: Option<i64>,
}

#[derive(Debug, PartialEq, Serialize)]
struct Output {
    verdict: &'static str,
    reason: &'static str,
    rectangle_cm: Option<[i64; 4]>,
    min_sq_cm: Option<i64>,
    max_sq_cm: Option<i64>,
    ls_center_fraction: Option<[i64; 4]>, // x numerator, denominator, y numerator, denominator
    ls_call: bool,
    non_actuation: bool,
}

fn refused(reason: &'static str) -> Output {
    Output { verdict: "refused", reason, rectangle_cm: None, min_sq_cm: None,
        max_sq_cm: None, ls_center_fraction: None, ls_call: false, non_actuation: true }
}

fn sq(v: i64) -> i64 { v*v }

fn pair(a: [i64;2], b: [i64;2], left: i64, right: i64) -> [i64;2] {
    let c = sq(right)-sq(left);
    [a[0]-b[1]+c, a[1]-b[0]+c]
}

// Both pairs share the same positive denominator. Reject exact empty
// intersections before rounding them outward to the cm lattice.
fn intersect(a: [i64;2], b: [i64;2], d: i64) -> Option<[i64;2]> {
    let lo = a[0].max(b[0]); let hi = a[1].min(b[1]);
    if lo > hi { None } else { Some([lo.div_euclid(d), -(-hi).div_euclid(d)]) }
}

fn dmin(p: i64, lo: i64, hi: i64) -> i64 { (lo-p).max(p-hi).max(0) }
fn dmax(p: i64, lo: i64, hi: i64) -> i64 { (p-lo).abs().max((p-hi).abs()) }

fn evaluate(input: Input) -> Output {
    if !input.independent { return refused("independence_not_declared"); }
    if !matches!(input.age_us, Some(a) if (0..=50_000).contains(&a)) { return refused("range_clock_unavailable_or_stale"); }
    let Some(p) = input.p_cm else { return refused("position_unavailable"); };
    if p.iter().any(|v| !(-LIMIT..=LIMIT).contains(v)) { return refused("position_outside_numeric_domain"); }
    let [Some(r0),Some(r1),Some(r2),Some(r3)] = input.ranges_cm else { return refused("missing_anchor"); };
    let r = [r0,r1,r2,r3];
    if r.iter().any(|v| !(0..=LIMIT).contains(v)) { return refused("range_outside_numeric_domain"); }
    let bounds = r.map(|v|[sq((v-EPS).max(0)),sq(v+EPS)]);
    let x = intersect(pair(bounds[0],bounds[1],X0,X1),pair(bounds[2],bounds[3],X0,X1),2*(X1-X0));
    let y = intersect(pair(bounds[0],bounds[2],Y0,Y1),pair(bounds[1],bounds[3],Y0,Y1),2*(Y1-Y0));

    // Centered squared-range least squares on the identical anchor data. The
    // denominator and cross products are exact even at the 2 m boundary.
    let xn = sq(r0)-sq(r1)+sq(r2)-sq(r3)+2*(sq(X1)-sq(X0));
    let xd = 4*(X1-X0);
    let yn = sq(r0)-sq(r2)+sq(r1)-sq(r3)+2*(sq(Y1)-sq(Y0));
    let yd = 4*(Y1-Y0);
    let ls_center_fraction = Some([xn,xd,yn,yd]);
    let common = (xd as i128)*(yd as i128);
    let dx = ((xn-p[0]*xd) as i128)*(yd as i128);
    let dy = ((yn-p[1]*yd) as i128)*(xd as i128);
    let ls_call = dx*dx + dy*dy <= (200*common)*(200*common);
    // LS is reported even if the range intervals contradict, so this
    // comparison does not quietly add the certificate's consistency guard.
    let (Some(x),Some(y)) = (x,y) else {
        return Output { ls_center_fraction,ls_call,..refused("empty_interval_intersection") };
    };
    let min_sq = sq(dmin(p[0],x[0],x[1]))+sq(dmin(p[1],y[0],y[1]));
    let max_sq = sq(dmax(p[0],x[0],x[1]))+sq(dmax(p[1],y[0],y[1]));
    let verdict = if max_sq<=sq(199) {"certified_within"} else if min_sq>sq(201) {"certified_outside"} else {"inconclusive"};
    Output { verdict, reason:"bounded_range_rectangle", rectangle_cm:Some([x[0],x[1],y[0],y[1]]),min_sq_cm:Some(min_sq),max_sq_cm:Some(max_sq),ls_center_fraction,ls_call,non_actuation:true }
}

fn main() {
    for line in io::stdin().lock().lines() {
        let row: Input = serde_json::from_str(&line.expect("input line")).expect("strict range schema");
        println!("{}",serde_json::to_string(&evaluate(row)).expect("output"));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    fn measurements() -> [Option<i64>;4] {
        [[X0,Y0],[X1,Y0],[X0,Y1],[X1,Y1]].map(|a|Some(((sq(a[0])+sq(a[1])) as f64).sqrt().round() as i64))
    }
    fn request(p: [i64;2]) -> Input { Input {p_cm:Some(p),ranges_cm:measurements(),independent:true,age_us:Some(0)} }
    #[test] fn known_point_inside_and_wrong_position_outside() {
        let yes=evaluate(request([0,0])); assert_eq!(yes.verdict,"certified_within");
        let b=yes.rectangle_cm.unwrap(); assert!(b[0]<=0 && b[1]>=0 && b[2]<=0 && b[3]>=0);
        assert_eq!(evaluate(request([1500,0])).verdict,"certified_outside");
    }
    #[test] fn near_boundary_is_inconclusive() {assert_eq!(evaluate(request([200,0])).verdict,"inconclusive");}
    #[test] fn missing_stale_and_untrusted_refuse() {
        let mut x=request([0,0]); x.ranges_cm[1]=None; assert_eq!(evaluate(x).reason,"missing_anchor");
        let mut x=request([0,0]); x.age_us=Some(50_001); assert_eq!(evaluate(x).reason,"range_clock_unavailable_or_stale");
        let mut x=request([0,0]); x.independent=false; assert_eq!(evaluate(x).reason,"independence_not_declared");
    }
    #[test] fn contradiction_and_exact_signed_rounding() {
        let mut x=request([0,0]); x.ranges_cm[1]=Some(x.ranges_cm[1].unwrap()+2000);
        assert_eq!(evaluate(x).reason,"empty_interval_intersection");
        assert_eq!(intersect([-7,9],[-8,8],3),Some([-3,3]));
        assert_eq!(intersect([1,2],[3,4],10),None);
    }
    #[test] fn unknown_truth_and_extreme_values_refuse() {
        assert!(serde_json::from_str::<Input>(r#"{"p_cm":[0,0],"ranges_cm":[1,2,3,4],"independent":true,"age_us":0,"truth":[0,0]}"#).is_err());
        let mut x=request([i64::MIN,0]); x.ranges_cm[0]=Some(i64::MAX); assert_eq!(evaluate(x).verdict,"refused");
    }
}
