use num_bigint::BigInt as Z;
use num_integer::Integer;
use num_traits::{Zero,Signed};
use serde_json::{json,Value,Map};
use std::collections::HashMap;
use std::io::{self,BufRead,Write};
use std::time::Instant;
mod sturm;
use sturm::{Sturm,power,quadratic};

#[allow(dead_code)]
mod cycles {
    include!("../../../permutation-cycle-20261222/kernel/src/main.rs");
    pub fn acquire(n:usize,e:&[(usize,usize,i64)],k:usize)->serde_json::Value {
        let edges=e.iter().map(|&(a,b,j)|(a,b,j as i128)).collect::<Vec<_>>();
        run(n,&edges,k,if k==2{"closed"}else{"connected"})
    }
}

type Sparse=Vec<Vec<(usize,i64)>>;
type Edge=(usize,usize,i64);
#[allow(dead_code)]
mod links {
    include!("../../../exact-spin-moments-20261222/kernel/src/main.rs");
    pub fn acquire(n:usize,e:&[Edge],s:usize,shift:i64)->serde_json::Value {
        let t=Instant::now();
        let (a,_basis)=spin_matrix(n,s,e,shift);
        let assembly=t.elapsed().as_secs_f64();
        let t=Instant::now();
        let (m,stats)=moments(&a);
        let trace=t.elapsed().as_secs_f64();
        json!({"spin":s,"dimension":a.len(),"moments":m.iter().map(ToString::to_string).collect::<Vec<_>>(),
               "assembly_seconds":assembly,"trace_seconds":trace,"stats":stats})
    }
    pub fn weight_zero(n:usize,e:&[Edge],shift:i64)->Sparse { magnetization(n,0,e,shift) }
}

fn integer(v:&Value)->Z {v.as_str().expect("integer string required").parse().expect("invalid integer")}
fn vec_z(v:&Value)->Vec<Z>{v.as_array().unwrap().iter().map(integer).collect()}

fn c_matrix(n:usize)->Sparse{
    let states=(0..1usize<<n).filter(|&b|b.count_ones() as usize==n/2).collect::<Vec<_>>();
    let mut loc=vec![usize::MAX;1<<n];
    for (i,&b) in states.iter().enumerate(){loc[b]=i;}
    states.iter().enumerate().map(|(i,&b)|{
        let mut row=vec![(i,(n/2) as i64)];
        for a in 0..n{for c in a+1..n{if ((b>>a)^(b>>c))&1!=0{
            row.push((loc[b^(1<<a)^(1<<c)],1));
        }}}
        row
    }).collect()
}
fn apply(a:&Sparse,v:&[Z])->Vec<Z>{
    a.iter().map(|r|r.iter().fold(Z::zero(),|acc,&(j,x)|if v[j].is_zero(){acc}else{acc+&v[j]*x})).collect()
}
fn project(c:&Sparse,n:usize,s:usize,mut v:Vec<Z>)->Vec<Z>{
    for j in 0..=n/2 {
        if j==s{continue;}
        let scalar=(j*(j+1)) as i64;
        v=apply(c,&v).into_iter().zip(v).map(|(a,b)|a-b*scalar).collect();
    }
    v
}
fn dot(a:&[Z],b:&[Z])->Z{
    a.iter().zip(b).fold(Z::zero(),|acc,(x,y)|if x.is_zero()||y.is_zero(){acc}else{acc+x*y})
}

struct State {
    n:usize, edges:Vec<Edge>, shift:i64, seq:Vec<Option<Vec<Z>>>,
    sturm:HashMap<(usize,usize),Option<Sturm>>, matrices:Option<(Sparse,Sparse)>,
}
impl State {
    fn new(n:usize,edges:Vec<Edge>)->Self{
        assert!(n>=2&&n<=12&&n%2==0);
        assert!(edges.iter().all(|&(a,b,j)|a<b&&b<n&&j.abs()<=3&&j!=0));
        let shift=3*edges.iter().map(|e|e.2.abs()).sum::<i64>();
        Self{n,edges,shift,seq:(0..=n/2).map(|_|None).collect(),sturm:HashMap::new(),matrices:None}
    }
    fn insert(&mut self,s:usize,values:Vec<Z>){
        if let Some(old)=&self.seq[s] {
            let k=old.len().min(values.len());
            assert_eq!(old[..k],values[..k]);
            if old.len()>=values.len(){return;}
        }
        self.seq[s]=Some(values);
    }
    fn acquire_cycle(&mut self,k:usize)->Value{
        let r=cycles::acquire(self.n,&self.edges,k);
        for (s,x) in r["spin_moments"].as_array().unwrap().iter().enumerate(){self.insert(s,vec_z(x));}
        r
    }
    fn acquire_link(&mut self,s:usize)->Value{
        let r=links::acquire(self.n,&self.edges,s,self.shift);
        self.insert(s,vec_z(&r["moments"]));r
    }
    fn screen_one(&mut self,s:usize,t:&Z,q:&Z)->Option<(usize,&'static str)>{
        if !t.is_positive(){return None;}
        let m=self.seq[s].as_ref()?;
        for k in (2..m.len()).step_by(2) {
            if power(m,k,t,q){return Some((k,"power"));}
            if k==2 {
                if quadratic(m,t,q){return Some((k,"atom_removal"));}
            }else{
                let g=self.sturm.entry((s,k)).or_insert_with(||Sturm::from_moments(m,k));
                if g.as_ref().is_some_and(|g|g.excludes(t,q)){return Some((k,"atom_removal"));}
            }
        }
        None
    }
    fn screen(&mut self,u:Z,q:Z,active:&[usize])->Value{
        assert!(q.is_positive());
        let t=Z::from(self.shift)*&q-u;
        let mut out=Map::new();
        for &s in active {
            if let Some((k,method))=self.screen_one(s,&t,&q){
                out.insert(s.to_string(),json!({"order":k,"method":method}));
            }
        }
        json!({"exclusions":out,"sturm_cached":self.sturm.len()})
    }
    fn upper(&mut self,s:usize,real:Vec<Z>,imag:Vec<Z>)->Value{
        let before=Instant::now();
        let built=self.matrices.is_none();
        let (a,c)=self.matrices.get_or_insert_with(||(links::weight_zero(self.n,&self.edges,self.shift),c_matrix(self.n)));
        let assembly=before.elapsed().as_secs_f64();
        assert_eq!(real.len(),a.len());assert_eq!(imag.len(),a.len());
        let p=project(c,self.n,s,real);let q=project(c,self.n,s,imag);
        let den=dot(&p,&p)+dot(&q,&q);
        if den.is_zero(){return json!({"upper":null,"built":built,"assembly_seconds":assembly});}
        let numerator=Z::from(self.shift)*&den-dot(&p,&apply(a,&p))-dot(&q,&apply(a,&q));
        let g=numerator.gcd(&den);
        json!({"upper_num":(&numerator/&g).to_string(),"upper_den":(&den/&g).to_string(),
               "built":built,"assembly_seconds":assembly})
    }
}

fn main()->Result<(),Box<dyn std::error::Error>>{
    let mut stdout=io::BufWriter::new(io::stdout().lock());let stdin=io::stdin();
    let mut state:Option<State>=None;
    writeln!(stdout,"READY")?;stdout.flush()?;
    for line in stdin.lock().lines(){
        let req:Value=serde_json::from_str(&line?)?;
        let t=Instant::now();
        let op=req["op"].as_str().unwrap();
        if op=="quit"{break;}
        let mut r=if op=="init" {
            let n=req["n"].as_u64().unwrap() as usize;
            let edges=req["edges"].as_array().unwrap().iter().map(|e|(
                e[0].as_u64().unwrap() as usize,e[1].as_u64().unwrap() as usize,e[2].as_i64().unwrap()
            )).collect();
            state=Some(State::new(n,edges));json!({"shift":state.as_ref().unwrap().shift})
        }else{
            let s=state.as_mut().expect("init first");
            match op {
                "cycle"=>s.acquire_cycle(req["order"].as_u64().unwrap() as usize),
                "link"=>s.acquire_link(req["s"].as_u64().unwrap() as usize),
                "screen"=>s.screen(integer(&req["U_num"]),integer(&req["U_den"]),
                    &req["active"].as_array().unwrap().iter().map(|x|x.as_u64().unwrap() as usize).collect::<Vec<_>>()),
                "upper"=>s.upper(req["s"].as_u64().unwrap() as usize,vec_z(&req["real"]),vec_z(&req["imag"])),
                _=>panic!("invalid command"),
            }
        };
        r["internal_seconds"]=json!(t.elapsed().as_secs_f64());
        writeln!(stdout,"{}",r)?;stdout.flush()?;
    }
    Ok(())
}

#[cfg(test)]
mod tests{
    use super::*;
    #[test] fn exact_projection(){
        let mut s=State::new(2,vec![(0,1,1)]);
        let a=s.upper(0,vec![1.into(),(-1).into()],vec![0.into(),0.into()]);
        assert_eq!(a["upper_num"],"-3");assert_eq!(a["upper_den"],"1");
        let b=s.upper(1,vec![1.into(),1.into()],vec![0.into(),0.into()]);
        assert_eq!(b["upper_num"],"1");assert_eq!(b["upper_den"],"1");
        let c=s.upper(0,vec![1.into(),1.into()],vec![0.into(),0.into()]);
        assert!(c["upper"].is_null());
    }
    #[test] fn prefix_identity(){
        let mut s=State::new(4,vec![(0,1,1),(0,3,-1),(1,2,3)]);
        s.acquire_cycle(2);s.acquire_cycle(4);
        for j in 0..=2{s.acquire_link(j);}
        assert!(s.seq.iter().all(|r|r.as_ref().unwrap().len()==13));
    }
}
