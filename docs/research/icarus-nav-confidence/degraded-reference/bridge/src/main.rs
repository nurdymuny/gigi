//! Registered research witness: bounded ranges, frame and temporal transport.
use serde::{Deserialize, Serialize};
use std::io::{self, BufRead};

type Rect = [i64;4]; // xmin,xmax,ymin,ymax, all cm
const A: [[i64;2];4] = [[-2000,-3000],[12000,-3000],[-2000,3000],[12000,3000]];
const LIMIT: i64 = 100_000;

#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
struct Odom { displacement_cm: [i64;2], matched: bool, independent: bool }
#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
struct Input {
    p_cm: Option<[i64;2]>, ranges_cm:[Option<i64>;4], anchor_bound_cm:i64,
    age_report_us:Option<i64>, clock_bound_us:i64,
    frame_trusted:bool, translation_only:bool, frame_offset_cm:[i64;2], frame_bound_cm:i64,
    odom:Option<Odom>,
}
#[derive(Clone, Debug, PartialEq, Serialize)]
struct Witness { verdict:&'static str, reason:&'static str, rectangle_cm:Option<Rect>, min_sq_cm:Option<i64>,max_sq_cm:Option<i64> }
#[derive(Debug, Serialize)]
struct Output {
    acquisition_ref_cm:Option<Rect>, age_upper_us:Option<i64>, speed_reach_cm:Option<i64>, odom_mode:&'static str,
    uncompensated:Witness, speed:Witness, fused:Witness,
    ls_center_fraction:Option<[i64;4]>, ls_call:bool, non_actuation:bool,
}
fn sq(a:i64)->i64 {a*a}
fn fail(reason:&'static str)->Witness {Witness{verdict:"refused",reason,rectangle_cm:None,min_sq_cm:None,max_sq_cm:None}}
fn reject(reason:&'static str)->Output {Output{acquisition_ref_cm:None,age_upper_us:None,speed_reach_cm:None,odom_mode:"unavailable",uncompensated:fail(reason),speed:fail(reason),fused:fail(reason),ls_center_fraction:None,ls_call:false,non_actuation:true}}
fn bounded(v:i64)->bool {(-LIMIT..=LIMIT).contains(&v)}
fn pair(a:[i64;2],b:[i64;2],lo:i64,hi:i64)->[i64;2] {let c=sq(hi)-sq(lo);[a[0]-b[1]+c,a[1]-b[0]+c]}
fn axis(a:[i64;2],b:[i64;2],d:i64)->Option<[i64;2]> {
    let l=a[0].max(b[0]);let h=a[1].min(b[1]);
    if l>h {None} else {Some([l.div_euclid(d),-(-h).div_euclid(d)])}
}
fn box_for(r:[i64;4],eps:i64)->Option<Rect> {
    let b=r.map(|v|[sq((v-eps).max(0)),sq(v+eps)]);
    let x=axis(pair(b[0],b[1],A[0][0],A[1][0]),pair(b[2],b[3],A[2][0],A[3][0]),2*(A[1][0]-A[0][0]))?;
    let y=axis(pair(b[0],b[2],A[0][1],A[2][1]),pair(b[1],b[3],A[1][1],A[3][1]),2*(A[2][1]-A[0][1]))?;
    Some([x[0],x[1],y[0],y[1]])
}
fn translate(b:Rect,d:[i64;2],radius:i64)->Rect {[b[0]+d[0]-radius,b[1]+d[0]+radius,b[2]+d[1]-radius,b[3]+d[1]+radius]}
fn intersect(a:Rect,b:Rect)->Option<Rect> {let c=[a[0].max(b[0]),a[1].min(b[1]),a[2].max(b[2]),a[3].min(b[3])];if c[0]>c[1]||c[2]>c[3] {None}else{Some(c)}}
fn witness(p:[i64;2],b:Rect)->Witness {
    let min=|v:i64,l:i64,h:i64| (l-v).max(v-h).max(0_i64);
    let max=|v:i64,l:i64,h:i64| (v-l).abs().max((v-h).abs());
    let lo=sq(min(p[0],b[0],b[1]))+sq(min(p[1],b[2],b[3]));
    let hi=sq(max(p[0],b[0],b[1]))+sq(max(p[1],b[2],b[3]));
    let verdict=if hi<=sq(199){"certified_within"}else if lo>sq(201){"certified_outside"}else{"inconclusive"};
    Witness{verdict,reason:"bounded_box",rectangle_cm:Some(b),min_sq_cm:Some(lo),max_sq_cm:Some(hi)}
}
fn evaluate(q:Input)->Output {
    if !q.frame_trusted {return reject("frame_untrusted")}
    if !q.translation_only {return reject("nontranslation_frame")}
    let Some(age)=q.age_report_us else{return reject("clock_unavailable_or_stale")};
    if !(0..=1_000_000).contains(&age)||!(0..=1_000_000).contains(&q.clock_bound_us)||age+q.clock_bound_us>1_000_000{return reject("clock_unavailable_or_stale")}
    let tau=age+q.clock_bound_us;
    let Some(p)=q.p_cm else{return reject("position_unavailable")};
    let [Some(r0),Some(r1),Some(r2),Some(r3)]=q.ranges_cm else{return reject("missing_anchor")};
    let r=[r0,r1,r2,r3];
    if p.iter().chain(q.frame_offset_cm.iter()).any(|v|!bounded(*v))||r.iter().any(|v|!(0..=LIMIT).contains(v))||!(0..=100).contains(&q.anchor_bound_cm)||!(0..=100).contains(&q.frame_bound_cm){return reject("numeric_domain")}
    let usable=q.odom.filter(|v|v.matched&&v.independent);
    if usable.as_ref().is_some_and(|v|v.displacement_cm.iter().any(|v|!bounded(*v))){return reject("numeric_domain")}
    let delta=usable.as_ref().map_or([0,0],|v|v.displacement_cm);
    let odom_mode=if tau==0 {"synchronous"}else if usable.is_some(){"paired"}else{"speed_fallback"};
    let reach=if tau==0 {0}else{(600*tau+100_000+999_999)/1_000_000};
    let xd=4*(A[1][0]-A[0][0]);let yd=4*(A[2][1]-A[0][1]);
    let xn=sq(r0)-sq(r1)+sq(r2)-sq(r3)+2*(sq(A[1][0])-sq(A[0][0]))+xd*(delta[0]-q.frame_offset_cm[0]);
    let yn=sq(r0)-sq(r2)+sq(r1)-sq(r3)+2*(sq(A[2][1])-sq(A[0][1]))+yd*(delta[1]-q.frame_offset_cm[1]);
    let ls_center_fraction=Some([xn,xd,yn,yd]);
    let dx=i128::from(xn-p[0]*xd)*i128::from(yd);let dy=i128::from(yn-p[1]*yd)*i128::from(xd);
    let rhs=200*i128::from(xd)*i128::from(yd);let ls_call=dx*dx+dy*dy<=rhs*rhs;
    let Some(acquisition)=box_for(r,10+q.anchor_bound_cm) else {return Output{age_upper_us:Some(tau),speed_reach_cm:Some(reach),odom_mode,ls_center_fraction,ls_call,..reject("empty_range_intersection")}};
    let world=translate(acquisition,[-q.frame_offset_cm[0],-q.frame_offset_cm[1]],q.frame_bound_cm);
    let speed=translate(world,[0,0],reach);
    let fused=if tau==0||usable.is_none(){witness(p,speed)}else{match intersect(speed,translate(world,delta,6)){Some(b)=>witness(p,b),None=>fail("empty_motion_intersection")}};
    Output{acquisition_ref_cm:Some(acquisition),age_upper_us:Some(tau),speed_reach_cm:Some(reach),odom_mode,uncompensated:witness(p,world),speed:witness(p,speed),fused,ls_center_fraction,ls_call,non_actuation:true}
}
fn main(){for line in io::stdin().lock().lines(){let q:Input=serde_json::from_str(&line.expect("line")).expect("strict schema");println!("{}",serde_json::to_string(&evaluate(q)).expect("output"));}}

#[cfg(test)]
mod tests {
    use super::*;
    fn ranges(z:[i64;2])->[Option<i64>;4]{A.map(|a|Some(((sq(z[0]-a[0])+sq(z[1]-a[1])) as f64).sqrt().round() as i64))}
    fn input(z:[i64;2],p:[i64;2])->Input{Input{p_cm:Some(p),ranges_cm:ranges(z),anchor_bound_cm:0,age_report_us:Some(0),clock_bound_us:0,frame_trusted:true,translation_only:true,frame_offset_cm:[0,0],frame_bound_cm:0,odom:None}}
    #[test] fn point_and_rounding(){assert_eq!(evaluate(input([0,0],[0,0])).fused.verdict,"certified_within");assert_eq!(evaluate(input([0,0],[1500,0])).fused.verdict,"certified_outside");assert_eq!(axis([-7,9],[-8,8],3),Some([-3,3]));assert_eq!(axis([1,2],[3,4],10),None);}
    #[test] fn motion_and_fallback(){let mut q=input([0,0],[240,0]);q.age_report_us=Some(600_000);let a=evaluate(q.clone());assert_eq!(a.fused,a.speed);assert_eq!(a.fused.verdict,"inconclusive");q.odom=Some(Odom{displacement_cm:[240,0],matched:true,independent:true});let b=evaluate(q.clone());assert_eq!(b.fused.verdict,"certified_within");q.odom.as_mut().unwrap().displacement_cm=[1400,0];assert_eq!(evaluate(q).fused.reason,"empty_motion_intersection");}
    #[test] fn frame_translation(){let mut q=input([1500,0],[0,0]);assert_eq!(evaluate(q.clone()).fused.verdict,"certified_outside");q.frame_offset_cm=[1500,0];q.frame_bound_cm=4;assert_eq!(evaluate(q.clone()).fused.verdict,"certified_within");q.translation_only=false;assert_eq!(evaluate(q.clone()).fused.reason,"nontranslation_frame");q.frame_trusted=false;assert_eq!(evaluate(q).fused.reason,"frame_untrusted");}
    #[test] fn stale_missing_inconsistent(){let mut q=input([0,0],[0,0]);q.age_report_us=Some(980_000);q.clock_bound_us=50_000;assert_eq!(evaluate(q).fused.reason,"clock_unavailable_or_stale");let mut q=input([0,0],[0,0]);q.ranges_cm[1]=None;assert_eq!(evaluate(q).fused.reason,"missing_anchor");let mut q=input([0,0],[0,0]);q.ranges_cm[1]=Some(q.ranges_cm[1].unwrap()+2000);assert_eq!(evaluate(q).fused.reason,"empty_range_intersection");}
    #[test] fn strict_truth_schema(){assert!(serde_json::from_str::<Input>(r#"{"p_cm":[0,0],"ranges_cm":[1,2,3,4],"anchor_bound_cm":0,"age_report_us":0,"clock_bound_us":0,"frame_trusted":true,"translation_only":true,"frame_offset_cm":[0,0],"frame_bound_cm":0,"odom":null,"truth":[0,0]}"#).is_err());}
}
