use num_bigint::BigInt;
use serde_json::{json, Value};
use std::collections::{BTreeMap, HashMap};
use std::io::{self, Read};
use std::time::Instant;

type Sparse = Vec<Vec<(usize, i64)>>;
type Edge = (usize, usize, i64);
type Pattern = Vec<usize>;
const HALF: usize = 6;

fn popcount(x: usize) -> usize {
    x.count_ones() as usize
}

fn add(map: &mut BTreeMap<usize, i64>, i: usize, x: i64) {
    let v = map.get(&i).copied().unwrap_or(0).checked_add(x).expect("assembly overflow");
    if v == 0 { map.remove(&i); } else { map.insert(i,v); }
}

fn matrix_maps(maps: Vec<BTreeMap<usize,i64>>) -> Sparse {
    maps.into_iter().map(|m| m.into_iter().collect()).collect()
}

fn transpose(a: &Sparse) -> Sparse {
    let mut out = vec![Vec::new(); a.len()];
    for (i,row) in a.iter().enumerate() {
        for &(j,v) in row { out[j].push((i,v)); }
    }
    out
}

fn magnetization(n: usize, m: usize, edges: &[Edge], shift: i64) -> Sparse {
    let states: Vec<usize> = (0..1<<n).filter(|&b| popcount(b)==n/2+m).collect();
    let mut index = vec![usize::MAX;1<<n];
    for (i,&b) in states.iter().enumerate() { index[b]=i; }
    states.iter().enumerate().map(|(i,&b)| {
        let mut row=BTreeMap::new();
        add(&mut row,i,shift);
        for &(p,q,j) in edges {
            let diff=((b>>p)^(b>>q))&1!=0;
            add(&mut row,i,if diff {j} else {-j});
            if diff { add(&mut row,index[b^(1<<p)^(1<<q)],-2*j); }
        }
        row.into_iter().collect()
    }).collect()
}

fn patterns(n: usize, pairs: usize) -> Vec<Pattern> {
    let mut out=Vec::new();
    for close in 0..1<<n {
        if popcount(close)!=pairs {continue;}
        let mut stack=Vec::new();
        let mut links=vec![n;n];
        let mut valid=true;
        for j in 0..n {
            if (close>>j)&1==0 {stack.push(j);}
            else if let Some(i)=stack.pop() {
                links[i]=j; links[j]=i;
            } else {valid=false; break;}
        }
        if valid {out.push(links);}
    }
    out
}

// Action of twice the singlet projector on adjacent sites.
fn local_reconnect(links: &Pattern, i: usize) -> Option<(Pattern,i64)> {
    let n=links.len();
    let j=i+1;
    let a=links[i]; let b=links[j];
    if a==n && b==n {return None;}
    if a==j {assert_eq!(b,i); return Some((links.clone(),2));}
    let mut new=links.clone();
    new[i]=j; new[j]=i;
    if a<n {new[a]=b;}
    if b<n {new[b]=a;}
    Some((new,1))
}

fn spin_matrix(n: usize, s: usize, edges: &[Edge], shift: i64) -> (Sparse,Vec<Pattern>) {
    let basis=patterns(n,n/2-s);
    let index: HashMap<Pattern,usize> = basis.iter().cloned().enumerate().map(|(i,p)|(p,i)).collect();
    let local: Vec<Vec<Option<(usize,i64)>>>=(0..n-1).map(|i|
        basis.iter().map(|p| local_reconnect(p,i).map(|(q,c)|(*index.get(&q).expect("invalid link reconnection"),c))).collect()
    ).collect();
    let mut cols=vec![BTreeMap::new();basis.len()];
    let identity=shift+edges.iter().map(|e|e.2).sum::<i64>();
    for (i,col) in cols.iter_mut().enumerate() {
        add(col,i,identity);
        for &(a,b,j) in edges {
            // This palindrome is the transposition of a and b.
            let word=(a..b).chain((a..b-1).rev());
            let mut v=BTreeMap::from([(i,1i64)]);
            for k in word {
                let mut next=v.clone();
                for (&src,&c) in &v {
                    if let Some((dst,coeff))=local[k][src] {
                        add(&mut next,dst,-c.checked_mul(coeff).expect("exchange overflow"));
                    }
                }
                v=next;
            }
            for (dst,c) in v {add(col,dst,c.checked_mul(-2*j).expect("exchange overflow"));}
        }
    }
    (transpose(&matrix_maps(cols)),basis)
}

#[derive(Default)]
struct Counts {propagations:u64, mad:u64, dots:u64}

fn propagate(v:&[i64], out:&mut [i64], a:&Sparse, proven:bool, c:&mut Counts)->Option<()> {
    out.fill(0);
    c.propagations+=1;
    for (i,&x) in v.iter().enumerate() {
        if x==0 {continue;}
        c.mad+=a[i].len() as u64;
        if proven {
            // Absolute row/column sum bound certifies every partial accumulation.
            for &(j,y) in &a[i] {out[j]+=x*y;}
        } else {
            for &(j,y) in &a[i] {out[j]=out[j].checked_add(x.checked_mul(y)?)?;}
        }
    }
    Some(())
}

fn dot(a:&[i64],b:&[i64],old:i128,c:&mut Counts)->Option<i128> {
    let mut accum=old;
    for (&x,&y) in a.iter().zip(b) {
        if x!=0 && y!=0 {
            c.dots+=1;
            accum=accum.checked_add(i128::from(x)*i128::from(y))?;
        }
    }
    Some(accum)
}

fn max_sum(a:&Sparse)->u128 {
    a.iter().map(|r| r.iter().map(|v| u128::from(v.1.unsigned_abs())).sum()).max().unwrap_or(0)
}

fn half_fixed(a:&Sparse, at:&Sparse, sym:bool, bound:u128) -> Option<(Vec<BigInt>,Counts)> {
    let d=a.len();
    let proven=bound.checked_pow(HALF as u32).map_or(false, |x| x<=i64::MAX as u128);
    let mut moments=[0i128;2*HALF+1];
    moments[0]=d as i128;
    let mut counts=Counts::default();
    let mut r=vec![0i64;d]; let mut rp=vec![0i64;d];
    let mut col=vec![0i64;d]; let mut cp=vec![0i64;d];
    for i in 0..d {
        r.fill(0); r[i]=1;
        col.fill(0); col[i]=1;
        for k in 1..=HALF {
            propagate(&r,&mut rp,a,proven,&mut counts)?;
            if sym {
                moments[2*k-1]=dot(&r,&rp,moments[2*k-1],&mut counts)?;
                moments[2*k]=dot(&rp,&rp,moments[2*k],&mut counts)?;
            } else {
                propagate(&col,&mut cp,at,proven,&mut counts)?;
                moments[2*k-1]=dot(&r,&cp,moments[2*k-1],&mut counts)?;
                moments[2*k]=dot(&rp,&cp,moments[2*k],&mut counts)?;
                std::mem::swap(&mut col,&mut cp);
            }
            std::mem::swap(&mut r,&mut rp);
        }
    }
    Some((moments.into_iter().map(BigInt::from).collect(),counts))
}

fn half_big(a:&Sparse,at:&Sparse,sym:bool)->(Vec<BigInt>,Counts) {
    let d=a.len(); let z=BigInt::from(0);
    let mut moments=vec![z.clone();2*HALF+1]; moments[0]=BigInt::from(d);
    let mut counts=Counts::default();
    for i in 0..d {
        let mut r=vec![z.clone();d];r[i]=1.into();
        let mut col=r.clone();
        for k in 1..=HALF {
            let mut p=vec![z.clone();d]; let mut q=vec![z.clone();d];
            for (u,x) in r.iter().enumerate() {
                if x!=&z {
                    counts.mad+=a[u].len() as u64;
                    for &(v,y) in &a[u] {p[v]+=x*y;}
                }
            }
            counts.propagations+=1;
            if sym {q=p.clone();}
            else {
                for (u,x) in col.iter().enumerate() {
                    if x!=&z {
                        counts.mad+=at[u].len() as u64;
                        for &(v,y) in &at[u] {q[v]+=x*y;}
                    }
                }
                counts.propagations+=1;
            }
            for v in 0..d {
                if r[v]!=z && q[v]!=z {moments[2*k-1]+=&r[v]*&q[v];counts.dots+=1;}
                if p[v]!=z && q[v]!=z {moments[2*k]+=&p[v]*&q[v];counts.dots+=1;}
            }
            r=p; col=q;
        }
    }
    (moments,counts)
}

fn moments(a:&Sparse)->(Vec<BigInt>,Value) {
    let at=transpose(a);
    let sym=a==&at;
    let bound=max_sum(a).max(max_sum(&at));
    let (m,c,fallback)=match half_fixed(a,&at,sym,bound) {
        Some((m,c))=>(m,c,false),
        None=>{let (m,c)=half_big(a,&at,sym);(m,c,true)}
    };
    (m,json!({"symmetric":sym,"row_column_bound":bound.to_string(),"fallback":fallback,
             "propagations":c.propagations,"multiply_adds":c.mad,"dot_products":c.dots}))
}

fn run(n:usize,edges:&[Edge],mode:&str)->Value {
    assert!(n>=2 && n<=14 && n%2==0);
    assert!(edges.iter().all(|&(a,b,j)| a<b && b<n && j.abs()<=3 && j!=0));
    let shift=3*edges.iter().map(|e|e.2.abs()).sum::<i64>();
    let t=Instant::now();
    let mut rows=Vec::new(); let mut raw=Vec::new();
    for s in 0..=n/2 {
        let t0=Instant::now();
        let (a,basis)=if mode=="mag" {(magnetization(n,s,edges,shift),vec![])}
          else {spin_matrix(n,s,edges,shift)};
        let assembly=t0.elapsed().as_secs_f64();
        let nz=a.iter().map(Vec::len).sum::<usize>();
        if mode=="audit" {
            rows.push(json!({"s":s,"basis":basis,"matrix":a,"dimension":a.len(),"nonzeros":nz}));
            continue;
        }
        let t1=Instant::now();
        let (m,stats)=moments(&a);
        let trace=t1.elapsed().as_secs_f64();
        rows.push(json!({"s":s,"dimension":a.len(),"nonzeros":nz,"assembly_seconds":assembly,
            "trace_seconds":trace,"moments":m.iter().map(ToString::to_string).collect::<Vec<_>>(),"stats":stats}));
        raw.push(m);
    }
    let spin=if mode=="mag" {
        raw.iter().enumerate().map(|(s,m)| m.iter().enumerate().map(|(j,v)| {
            if s+1<raw.len() {(v-&raw[s+1][j]).to_string()} else {v.to_string()}
        }).collect::<Vec<_>>()).collect::<Vec<_>>()
    } else {
        raw.iter().map(|m|m.iter().map(ToString::to_string).collect()).collect()
    };
    json!({"n":n,"mode":mode,"shift":shift,"sectors":rows,"spin_moments":spin,
           "total_seconds":t.elapsed().as_secs_f64()})
}

fn main()->Result<(),Box<dyn std::error::Error>> {
    let mode=std::env::args().nth(1).ok_or("missing mode")?;
    if !["mag","spin","audit"].contains(&mode.as_str()) {return Err("unknown mode".into());}
    let mut input=String::new();io::stdin().read_to_string(&mut input)?;
    let mut it=input.split_whitespace();
    let n:usize=it.next().ok_or("n")?.parse()?;
    let count:usize=it.next().ok_or("edge count")?.parse()?;
    let mut edges=Vec::new();
    for _ in 0..count {
        edges.push((it.next().ok_or("a")?.parse()?,it.next().ok_or("b")?.parse()?,it.next().ok_or("J")?.parse()?));
    }
    if it.next().is_some(){return Err("extra input".into());}
    println!("{}",run(n,&edges,&mode));
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn two_spin() {
        for j in [1,-1] {
            let r=run(2,&[(0,1,j)],"spin");
            let q=run(2,&[(0,1,j)],"mag");
            let a=if j==1 {6i64}else{0};
            let b=if j==1 {2i64}else{4};
            assert_eq!(r["spin_moments"],q["spin_moments"]);
            assert_eq!(r["spin_moments"],json!([ (0..=12).map(|k|a.pow(k).to_string()).collect::<Vec<_>>(),
                                                (0..=12).map(|k|b.pow(k).to_string()).collect::<Vec<_>>() ]));
        }
    }
    #[test]
    fn nonsymmetric() {
        let a=vec![vec![(0,2),(1,5)],vec![(1,3)]];
        let (m,stats)=moments(&a);
        assert_eq!(stats["symmetric"],false);
        for k in 0..=12 {assert_eq!(m[k],BigInt::from(2).pow(k as u32)+BigInt::from(3).pow(k as u32));}
        assert_ne!(m[2],BigInt::from(4+25+9));
    }
    #[test]
    fn overflow_fallback() {
        let a=vec![vec![(0,1_000_000_000)]];
        let (m,stats)=moments(&a);
        assert_eq!(stats["fallback"],true);
        assert_eq!(m[12],BigInt::from(1_000_000_000).pow(12));
    }
    #[test]
    fn four_site_wrap() {
        let e=[(0,1,1),(0,3,-2),(1,2,3),(2,3,1),(0,2,-1)];
        assert_eq!(run(4,&e,"mag")["spin_moments"],run(4,&e,"spin")["spin_moments"]);
    }
}
