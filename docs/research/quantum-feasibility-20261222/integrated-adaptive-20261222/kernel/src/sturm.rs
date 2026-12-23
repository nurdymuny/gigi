use num_bigint::BigInt as Z;
use num_integer::Integer;
use num_rational::BigRational as Q;
use num_traits::{Zero,One,Signed};

fn rat(v:&Z)->Q{Q::from_integer(v.clone())}

pub fn quadratic(m:&[Z],t:&Z,q:&Z)->bool{
    let (d,a,b)=(&m[0],&m[1],&m[2]);
    let delta=d*b-a*a;
    if t<=&Z::zero()||delta<=Z::zero()||d*t<=a*q{return false;}
    d*t*t-Z::from(2)*a*t*q+b*q*q>delta*q*q
}
pub fn power(m:&[Z],k:usize,t:&Z,q:&Z)->bool{
    t.is_positive() && &m[k]*q.pow(k as u32)<t.pow(k as u32)
}

fn inverse_pd(m:&[Z],s:usize)->Option<Vec<Vec<Q>>>{
    let n=s+1;
    let mut aug=(0..n).map(|i|(0..2*n).map(|j|
        if j<n {rat(&m[i+j])}else{Q::from_integer(Z::from((i==j-n) as i32))}
    ).collect::<Vec<_>>()).collect::<Vec<_>>();
    for k in 0..n {
        let p=aug[k][k].clone();
        if !p.is_positive(){return None;}
        for x in &mut aug[k]{*x/=p.clone();}
        let row=aug[k].clone();
        for i in 0..n {
            if i==k{continue;}
            let f=aug[i][k].clone();
            if f.is_zero(){continue;}
            for j in 0..2*n{aug[i][j]-=&f*&row[j];}
        }
    }
    Some(aug.into_iter().map(|r|r[n..].to_vec()).collect())
}
fn trim(p:&mut Vec<Q>){while p.last().is_some_and(Zero::is_zero){p.pop();}}
fn primitive(p:&[Q])->Vec<Z>{
    if p.is_empty(){return vec![];}
    let l=p.iter().fold(Z::one(),|a,v|a.lcm(v.denom()));
    let mut v=p.iter().map(|x|x.numer()*(&l/x.denom())).collect::<Vec<_>>();
    let g=v.iter().fold(Z::zero(),|a,b|a.gcd(&b.abs()));
    if !g.is_zero(){for x in &mut v{*x/=&g;}}
    v
}
fn remainder(mut a:Vec<Q>,b:&[Q])->Vec<Q>{
    assert!(!b.is_empty());
    trim(&mut a);
    while a.len()>=b.len() {
        let off=a.len()-b.len();
        let factor=a.last().unwrap()/b.last().unwrap();
        for (i,v) in b.iter().enumerate(){a[off+i]-=&factor*v;}
        trim(&mut a);
    }
    a
}

pub struct Sturm {polys:Vec<Vec<Z>>}
impl Sturm {
    pub fn from_moments(m:&[Z],k:usize)->Option<Self>{
        let s=k/2;
        let inv=inverse_pd(m,s)?;
        let mut p=vec![Q::zero();2*s+1];p[0]=-Q::one();
        for i in 0..=s{for j in 0..=s{p[i+j]+=&inv[i][j];}}
        trim(&mut p);
        assert!(p.len()>=2);
        let mut polys=vec![primitive(&p)];
        let mut b=(1..p.len()).map(|j|&p[j]*Q::from_integer(Z::from(j))).collect::<Vec<_>>();
        trim(&mut b);polys.push(primitive(&b));
        let mut a=p;
        while !b.is_empty() {
            let mut rem=remainder(a,&b);
            if rem.is_empty(){break;}
            for x in &mut rem{*x=-x.clone();}
            let ints=primitive(&rem);
            a=b;b=ints.iter().map(rat).collect();polys.push(ints);
        }
        Some(Self{polys})
    }
    fn sign_at(p:&[Z],t:&Z,q:&Z)->i32{
        let mut v=p.last().unwrap().clone();let mut qpow=Z::one();
        for c in p[..p.len()-1].iter().rev(){qpow*=q;v=v*t+c*&qpow;}
        if v.is_positive(){1}else if v.is_negative(){-1}else{0}
    }
    fn variations(signs:impl Iterator<Item=i32>)->usize{
        let mut last=0;let mut changes=0;
        for s in signs{if s==0{continue;}if last!=0&&last!=s{changes+=1;}last=s;}
        changes
    }
    pub fn excludes(&self,t:&Z,q:&Z)->bool{
        if !t.is_positive()||Self::sign_at(&self.polys[0],t,q)<=0{return false;}
        let at=Self::variations(self.polys.iter().map(|p|Self::sign_at(p,t,q)));
        let inf=Self::variations(self.polys.iter().map(|p|if p.last().unwrap().is_positive(){1}else{-1}));
        at==inf
    }
}

#[cfg(test)]
mod tests{
    use super::*;
    fn atoms(a:&[i64])->Vec<Z>{(0..=12).map(|k|a.iter().map(|&x|Z::from(x).pow(k)).sum()).collect()}
    #[test] fn quadratic_matches_sturm(){
        for a in [vec![0,1],vec![1,3],vec![1,1,2],vec![2,2],vec![0,2,5,8]]{
            let m=atoms(&a);
            for t in 1..=20{
                let t=Z::from(t);let q=Z::from(2);
                let general=Sturm::from_moments(&m,2).is_some_and(|p|p.excludes(&t,&q));
                assert_eq!(quadratic(&m,&t,&q),general);
            }
        }
    }
    #[test] fn strict_and_singular(){
        let m=atoms(&[1,3]);let q=Z::one();
        assert!(!quadratic(&m,&Z::from(3),&q));assert!(quadratic(&m,&Z::from(4),&q));
        assert!(!quadratic(&atoms(&[2,2]),&Z::from(3),&q));
        assert!(Sturm::from_moments(&atoms(&[2,2]),4).is_none());
    }
    #[test] fn higher_sturm(){
        for a in [vec![0,1,3],vec![0,2,4,5],vec![1,2,3,4,5,6,7]]{
            let m=atoms(&a);
            for k in [4,6,8,10,12]{
                if let Some(g)=Sturm::from_moments(&m,k){
                    for t in 1..=15{if g.excludes(&Z::from(t),&Z::one()){assert!(t>*a.iter().max().unwrap());}}
                    assert!(g.excludes(&Z::from(100),&Z::one()));
                }
            }
        }
    }
}
