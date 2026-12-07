use super::{matrix, Frame, Observation, RCOND, CONDITION_LIMIT};
use nalgebra::{DMatrix as Matrix,DVector as Vector};
use serde::Serialize;
use serde_json::{json,Value};
use std::collections::BTreeMap;
#[derive(Clone)]
struct Fit { support: Vec<usize>, coefficients: Vector<f64>, loss: f64 }
#[derive(Default,Serialize)]
struct Work { fits: usize, backward_factorizations: usize, qr_deletions: usize, accepted_swaps: usize }
struct Solver<'a> {
    f: &'a Frame, r: &'a Matrix<f64>, o: &'a Observation, w: Vector<f64>, budget: usize,
    tolerance: f64, updated: bool, cache: BTreeMap<Vec<usize>,Fit>, work: Work, trace: Vec<Value>, detail: bool,
}
fn subset(r: &Matrix<f64>,s: &[usize]) -> Matrix<f64> {Matrix::from_fn(r.nrows(),s.len(),|i,j|r[(i,s[j])])}
fn upper_solve(r: &Matrix<f64>,b: &Vector<f64>) -> Result<Vector<f64>,String> {
    r.solve_upper_triangular(b).filter(|a|a.iter().all(|x|x.is_finite())).ok_or("singular triangular solve; reprepare or use forward fallback".into())
}
// Q R remains the same surviving dictionary. No inverse-Gram update.
fn qr_delete(q: &Matrix<f64>,r: &Matrix<f64>,column: usize) -> (Matrix<f64>,Matrix<f64>) {
    let n=r.ncols(); let mut rr=r.clone().remove_column(column); let mut qq=q.clone();
    for i in column..n-1 {
        let a=rr[(i,i)]; let b=rr[(i+1,i)]; let h=a.hypot(b);
        let (c,s)=if h==0. {(1.,0.)} else {(a/h,b/h)};
        for j in i..n-1 {let x=rr[(i,j)];let y=rr[(i+1,j)];rr[(i,j)]=c*x+s*y;rr[(i+1,j)]=-s*x+c*y;}
        for j in 0..qq.nrows() {let x=qq[(j,i)];let y=qq[(j,i+1)];qq[(j,i)]=c*x+s*y;qq[(j,i+1)]=-s*x+c*y;}
    }
    (qq.remove_column(n-1),rr.remove_row(n-1))
}
impl Solver<'_> {
    fn measure(&self,s: Vec<usize>,a: Vector<f64>) -> Result<Fit,String> {
        let residual=&self.w-subset(self.r,&s)*&a; let loss=residual.norm_squared()+self.o.perpendicular;
        if !loss.is_finite() || a.iter().any(|x|!x.is_finite()) {return Err("fit exceeds numerical dynamic range".into());}
        Ok(Fit{support:s,coefficients:a,loss})
    }
    fn fit(&mut self,mut s: Vec<usize>) -> Result<Fit,String> {
        s.sort_unstable(); if let Some(f)=self.cache.get(&s) {return Ok(f.clone());}
        let a=subset(self.r,&s);
        let coefficients=if s.is_empty() {Vector::zeros(0)} else if self.f.rank==self.f.atoms && self.f.condition.unwrap_or(f64::INFINITY)<=CONDITION_LIMIT {
            let (q,r)=a.qr().unpack(); upper_solve(&r,&(q.transpose()*&self.w))?
        } else {
            let svd=a.svd(true,true); let cutoff=RCOND*svd.singular_values.max(); svd.solve(&self.w,cutoff).map_err(|e|e.to_string())?
        };
        let f=self.measure(s.clone(),coefficients)?; self.cache.insert(s,f.clone()); self.work.fits+=1; Ok(f)
    }
    fn better(&self,a: &Fit,b: &Fit) -> bool {
        a.loss<b.loss-self.tolerance || ((a.loss-b.loss).abs()<=self.tolerance && (a.support.len(),&a.support)<(b.support.len(),&b.support))
    }
    fn forward(&mut self) -> Result<Fit,String> {
        let mut current=self.fit(vec![])?;
        while current.support.len()<self.budget {
            let mut best=current.clone();
            for j in 0..self.f.atoms {if !current.support.contains(&j) {
                let mut s=current.support.clone();s.push(j);let trial=self.fit(s)?;if self.better(&trial,&best) {best=trial;}
            }}
            if best.support==current.support {break;} current=best;
        } Ok(current)
    }
    fn backward(&mut self) -> Result<(Option<Fit>,String),String> {
        let reason=if self.f.atoms>self.f.rows {"refused_wide_dictionary"} else if self.f.rank<self.f.atoms {"refused_rank_deficient"} else if self.f.condition.unwrap_or(f64::INFINITY)>CONDITION_LIMIT {"refused_condition_limit"} else {""};
        if !reason.is_empty() {return Ok((None,reason.into()));}
        let mut support: Vec<usize>=(0..self.f.atoms).collect();
        let mut q=Matrix::identity(self.r.nrows(),self.r.nrows());let mut r=self.r.clone();let mut current=self.fit(support.clone())?;
        while support.len()>self.budget {
            if !self.updated {(q,r)=subset(self.r,&support).qr().unpack();self.work.backward_factorizations+=1;}
            let a=upper_solve(&r,&(q.transpose()*&self.w))?;
            let inverse=r.solve_upper_triangular(&Matrix::identity(r.nrows(),r.ncols())).ok_or("invalid dual solve")?;
            let costs: Vec<f64>=(0..support.len()).map(|i|a[i]*a[i]/inverse.row(i).norm_squared()).collect();
            if costs.iter().any(|x|!x.is_finite() || *x<0.) {return Ok((None,"refused_invalid_dual_cost".into()));}
            let minimum=costs.iter().copied().fold(f64::INFINITY,f64::min);
            let pos=costs.iter().position(|x|*x<=minimum+self.tolerance).unwrap();let removed=support.remove(pos);
            let trial=if self.updated {
                (q,r)=qr_delete(&q,&r,pos);self.work.qr_deletions+=1;
                let coefficients=if support.is_empty() {Vector::zeros(0)} else {upper_solve(&r,&(q.transpose()*&self.w))?};
                let f=self.measure(support.clone(),coefficients)?;self.cache.insert(support.clone(),f.clone());self.work.fits+=1;f
            } else {self.fit(support.clone())?};
            let measured=trial.loss-current.loss;
            if (measured-costs[pos]).abs()>1e-8*self.o.norm2.max(1.) {return Ok((None,"refused_deletion_identity".into()));}
            if self.detail {self.trace.push(json!({"operation":"delete","removed":removed,"predicted_cost":costs[pos],"measured_cost":measured}));}
            current=trial;
        } Ok((Some(current),"eligible_completed".into()))
    }
    fn swaps(&mut self,mut current: Fit) -> Result<(Fit,&'static str),String> {
        for _ in 0..100 {
            let mut best=current.clone();
            for removed in &current.support {for added in 0..self.f.atoms {if !current.support.contains(&added) {
                let mut s: Vec<usize>=current.support.iter().copied().filter(|j|j!=removed).collect();s.push(added);let trial=self.fit(s)?;
                if trial.loss<current.loss-self.tolerance && self.better(&trial,&best) {best=trial;}
            }}}
            if best.support==current.support {return Ok((current,"local_optimum"));}
            if self.detail {self.trace.push(json!({"operation":"swap","before":current.support,"after":best.support,"before_loss":current.loss,"after_loss":best.loss}));}
            self.work.accepted_swaps+=1;current=best;
        } Ok((current,"pass_cap_reached"))
    }
    fn run(mut self,method: &str) -> Result<Value,String> {
        let forward=self.forward()?;let mut best=forward.clone();let mut branch="forward";
        let mut status="not_requested".to_string();let mut backward_loss=None;let mut swap_status="not_requested";
        if matches!(method,"v2"|"hybrid"|"backward") {
            let (back,s)=self.backward()?;status=s;
            if let Some(back)=back {backward_loss=Some(back.loss);if method=="backward" || self.better(&back,&best) {best=back;branch="backward";}}
            else if method=="backward" {return Ok(json!({"support":null,"loss":null,"backward_status":status,"work":self.work}));}
        }
        if matches!(method,"v2"|"forward_swap") {(best,swap_status)=self.swaps(best)?;}
        if method!="backward" && self.better(&forward,&best) {best=forward.clone();}
        let mut result=json!({"support":best.support,"coefficients":best.coefficients.as_slice(),"loss":best.loss,
            "backward_status":status,"selected_branch":branch,"swap_status":swap_status,"forward_loss":forward.loss,"backward_loss":backward_loss,
            "residual_route":if best.loss.sqrt()>self.o.noise+1e-9 {"unresolved_residual"} else {"within_declared_noise_bound"},"work":self.work});
        if self.detail {
            let prediction=matrix(&self.f.q)*subset(self.r,&best.support)*&best.coefficients;
            result["prediction"]=json!(prediction.as_slice());result["trace"]=json!(self.trace);
        } Ok(result)
    }
}
pub(super) fn run(f: &Frame,r: &Matrix<f64>,o: &Observation,budget: usize,method: &str,updated: bool,detail: bool) -> Result<Value,String> {
    Solver{f,r,o,w:Vector::from_vec(o.w.clone()),budget,tolerance:1e-12*o.norm2.max(1.),updated,cache:BTreeMap::new(),work:Work::default(),trace:vec![],detail}.run(method)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn qr_deletions_preserve_the_actual_dictionary() {
        let a=Matrix::from_fn(7,5,|i,j|((i*11+j*7+3) as f64).sin()+if i==j {2.} else {0.});
        let (q,r)=a.clone().qr().unpack();
        for j in 0..5 {
            let (q1,r1)=qr_delete(&q,&r,j);
            assert!((&q1*&r1-a.clone().remove_column(j)).norm()<1e-12);
            assert!((q1.transpose()*&q1-Matrix::identity(4,4)).norm()<1e-12);
        }
    }
}
