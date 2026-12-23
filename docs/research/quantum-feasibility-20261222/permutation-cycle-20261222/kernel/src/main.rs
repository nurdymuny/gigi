use serde_json::{json, Value};
use std::collections::{BTreeMap,BTreeSet,HashMap};
use std::io::{self,BufRead,Write};
use std::time::Instant;

type Int=i128;
type Poly=Vec<Int>;
type Edge=(usize,usize,Int);
type LocalKey=Vec<(usize,usize,usize)>;

// All intermediate coefficient arithmetic is checked independently of build mode.
fn plus(a:Int,b:Int)->Int {a.checked_add(b).expect("coefficient overflow")}
fn times(a:Int,b:Int)->Int {a.checked_mul(b).expect("coefficient overflow")}
fn sub(a:Int,b:Int)->Int {a.checked_sub(b).expect("coefficient overflow")}
fn pow(a:Int,k:usize)->Int {a.checked_pow(k as u32).expect("power overflow")}
fn choose(n:usize,k:usize)->Int {
    if k>n{return 0;}
    let k=k.min(n-k);
    (1..=k).fold(1,|a,i|times(a,(n+1-i) as Int)/(i as Int))
}
fn factorial(n:usize)->Int {(1..=n).fold(1,|a,i|times(a,i as Int))}
fn pop(x:u32)->usize {x.count_ones() as usize}
fn scaled_add(out:&mut [Int],a:&[Int],s:Int) {
    assert!(a.len()<=out.len());
    for (x,y) in out.iter_mut().zip(a) {*x=plus(*x,times(*y,s));}
}
fn product(a:&[Int],b:&[Int])->Poly {
    let mut out=vec![0;a.len()+b.len()-1];
    for (i,&x) in a.iter().enumerate() {
        if x==0{continue;}
        for (j,&y) in b.iter().enumerate() {
            if y!=0{out[i+j]=plus(out[i+j],times(x,y));}
        }
    }
    out
}
fn cycle_polynomial(cycles:&[usize])->Poly {
    let mut p=vec![1];
    for &c in cycles {
        let len=p.len();p.resize(len+c,0);
        for j in (0..len).rev(){p[j+c]=plus(p[j+c],p[j]);}
    }
    p
}
fn from_perm(pi:&[usize])->Poly {
    let mut seen=vec![false;pi.len()];let mut cycles=Vec::new();
    for i in 0..pi.len() {
        if seen[i]{continue;}
        let mut j=i;let mut size=0;
        while !seen[j] {seen[j]=true;size+=1;j=pi[j];}
        cycles.push(size);
    }
    cycle_polynomial(&cycles)
}
fn char_at(poly:&[Int],p:usize)->Int {
    sub(poly[p],if p>0 {poly[p-1]}else{0})
}
fn char_type(n:usize,p:usize,cycles:&[usize])->Int {
    let used=cycles.iter().sum::<usize>();if used>n{return 0;}
    let mut full=cycles.to_vec();full.extend(std::iter::repeat_n(1,n-used));
    char_at(&cycle_polynomial(&full),p)
}
fn closed_two(n:usize,edges:&[Edge],c:Int)->Vec<Poly> {
    let w=edges.iter().map(|e|e.2).fold(0,plus);
    let q=edges.iter().map(|e|times(e.2,e.2)).fold(0,plus);
    let mut at=vec![0;n];
    for &(a,b,j) in edges {at[a]=plus(at[a],j);at[b]=plus(at[b],j);}
    let o=sub(at.iter().map(|&x|times(x,x)).fold(0,plus),times(2,q))/2;
    let d=sub(sub(times(w,w),q)/2,o);
    (0..=n/2).map(|s|{
        let p=n/2-s;
        let dim=char_type(n,p,&[]);
        let h=char_type(n,p,&[2]);
        let chi3=char_type(n,p,&[3]);
        let chi22=char_type(n,p,&[2,2]);
        let b1=times(w,h);
        let b2=plus(times(dim,q),plus(times(times(2,o),chi3),times(times(2,d),chi22)));
        vec![dim,sub(times(c,dim),times(2,b1)),
             plus(sub(times(times(c,c),dim),times(times(4,c),b1)),times(4,b2))]
    }).collect()
}

#[derive(Default)]
struct Stats {
    connected_sets:usize,multisets:usize,forest_shortcuts:usize,cache_hits:usize,
    local_words:usize,aggregated:usize,dp_states:usize,dp_branches:usize,
}

// List the connected edge sets by size. Grow through incident edges only.
fn connected_sets(n:usize,edges:&[Edge],k:usize)->Vec<BTreeSet<u32>> {
    let mut incident=vec![0u32;n];
    for (i,&(a,b,_)) in edges.iter().enumerate(){incident[a]|=1<<i;incident[b]|=1<<i;}
    let mut layers=vec![BTreeSet::new();k+1];
    for i in 0..edges.len(){layers[1].insert(1<<i);}
    for r in 1..k {
        let (left,right)=layers.split_at_mut(r+1);
        for &set in &left[r] {
            let mut possible=0u32;
            for (i,&(a,b,_)) in edges.iter().enumerate(){
                if set&(1<<i)!=0{possible|=incident[a]|incident[b];}
            }
            possible&=!set;
            while possible!=0 {
                let j=possible.trailing_zeros();
                right[0].insert(set|(1<<j));possible&=possible-1;
            }
        }
    }
    layers
}

fn local_words(key:&LocalKey,v:usize,order:usize,stats:&mut Stats)->Poly {
    fn rec(key:&LocalKey,counts:&mut [usize],perm:&mut [usize],left:usize,out:&mut Poly,words:&mut usize) {
        if left==0{
            *words+=1;scaled_add(out,&from_perm(perm),1);return;
        }
        for i in 0..counts.len() {
            if counts[i]==0{continue;}
            let (a,b,_)=key[i];counts[i]-=1;perm.swap(a,b);
            rec(key,counts,perm,left-1,out,words);
            perm.swap(a,b);counts[i]+=1;
        }
    }
    let mut counts:Vec<usize>=key.iter().map(|x|x.2).collect();
    let mut perm:Vec<usize>=(0..v).collect();
    let mut out=vec![0;v+1];
    rec(key,&mut counts,&mut perm,order,&mut out,&mut stats.local_words);
    out
}

fn compositions(rem:usize,len:usize,current:&mut Vec<usize>,f:&mut impl FnMut(&[usize])) {
    if len==1 {current.push(rem);f(current);current.pop();return;}
    for m in 1..=rem-(len-1) {
        current.push(m);compositions(rem-m,len-1,current,f);current.pop();
    }
}

#[derive(Clone)]
struct Term {support:u32,r:usize,p:Poly}

fn components(n:usize,edges:&[Edge],k:usize,stats:&mut Stats)->Vec<Vec<Term>> {
    let mut cache:HashMap<LocalKey,Poly>=HashMap::new();
    let mut agg:BTreeMap<(u32,usize),Poly>=BTreeMap::new();
    for (size,layer) in connected_sets(n,edges,k).into_iter().enumerate().skip(1) {
        stats.connected_sets+=layer.len();
        for set in layer {
            let ids:Vec<usize>=(0..edges.len()).filter(|&i|set&(1<<i)!=0).collect();
            let support=ids.iter().fold(0u32,|mask,&i|mask|(1<<edges[i].0)|(1<<edges[i].1));
            let verts:Vec<usize>=(0..n).filter(|&i|support&(1<<i)!=0).collect();
            let v=verts.len();
            let local:Vec<(usize,usize)>=ids.iter().map(|&i|
                (verts.binary_search(&edges[i].0).unwrap(),verts.binary_search(&edges[i].1).unwrap())).collect();
            for r in size..=k {
                compositions(r,size,&mut Vec::new(),&mut |m|{
                    stats.multisets+=1;
                    let weight=ids.iter().zip(m).fold(1,|acc,(&i,&r)|times(acc,pow(edges[i].2,r)));
                    let mut poly;
                    if r==size && v==size+1 {
                        stats.forest_shortcuts+=1;
                        poly=vec![0;v+1];poly[0]=factorial(r);poly[v]=factorial(r);
                    } else {
                        let key:LocalKey=local.iter().zip(m).map(|(&(a,b),&r)|(a,b,r)).collect();
                        if let Some(old)=cache.get(&key) {stats.cache_hits+=1;poly=old.clone();}
                        else {poly=local_words(&key,v,r,stats);cache.insert(key,poly.clone());}
                    }
                    let target=agg.entry((support,r)).or_insert_with(||vec![0;v+1]);
                    scaled_add(target,&poly,weight);
                });
            }
        }
    }
    let mut by_min=vec![Vec::new();n];
    for ((support,r),p) in agg {
        if p.iter().all(|x|*x==0){continue;}
        stats.aggregated+=1;
        by_min[support.trailing_zeros() as usize].push(Term{support,r,p});
    }
    by_min
}

struct Dp<'a> {
    terms:Vec<Vec<Term>>,
    memo:HashMap<(u32,usize),Poly>,
    stats:&'a mut Stats,
}
impl Dp<'_> {
    fn trace(&mut self,x:u32,k:usize)->Poly {
        let n=pop(x);
        if k==0{return (0..=n).map(|i|choose(n,i)).collect();}
        if x==0{return vec![0];}
        if let Some(p)=self.memo.get(&(x,k)){return p.clone();}
        self.stats.dp_states+=1;
        let v=x.trailing_zeros() as usize;
        let mut out=product(&self.trace(x&!(1<<v),k),&[1,1]);
        for i in 0..self.terms[v].len() {
            let term=&self.terms[v][i];
            if term.r>k || term.support&x!=term.support {continue;}
            let term=term.clone();
            self.stats.dp_branches+=1;
            let rest=self.trace(x&!term.support,k-term.r);
            let p=product(&term.p,&rest);
            scaled_add(&mut out,&p,choose(k,term.r));
        }
        self.memo.insert((x,k),out.clone());out
    }
}

fn connected(n:usize,e:&[Edge],k:usize,c:Int)->(Vec<Poly>,Vec<Poly>,Stats) {
    let mut stats=Stats::default();
    let terms=components(n,e,k,&mut stats);
    let mut dp=Dp{terms,memo:HashMap::new(),stats:&mut stats};
    let polys:Vec<Poly>=(0..=k).map(|r|dp.trace((1<<n)-1,r)).collect();
    let spin=(0..=n/2).map(|s|{
        let p=n/2-s;
        let b:Vec<Int>=polys.iter().map(|q|char_at(q,p)).collect();
        (0..=k).map(|j|(0..=j).fold(0,|acc,r|
            plus(acc,times(times(times(choose(j,r),pow(c,j-r)),pow(-2,r)),b[r])))).collect()
    }).collect();
    (spin,polys,stats)
}

fn run(n:usize,edges:&[Edge],k:usize,mode:&str)->Value {
    assert!(n>=2 && n<=14 && n%2==0 && [2,4,6].contains(&k));
    assert!(edges.len()<=28 && edges.iter().all(|&(a,b,j)|a<b&&b<n&&j.abs()<=3&&j!=0));
    assert_eq!(edges.iter().map(|x|(x.0,x.1)).collect::<BTreeSet<_>>().len(),edges.len());
    let start=Instant::now();
    let m=times(3,edges.iter().map(|x|x.2.abs()).fold(0,plus));
    let c=plus(m,edges.iter().map(|x|x.2).fold(0,plus));
    let (spin,polys,stats)=if mode=="closed" {
        assert_eq!(k,2);(closed_two(n,edges,c),vec![],Stats::default())
    }else{
        assert_eq!(mode,"connected");connected(n,edges,k,c)
    };
    let elapsed=start.elapsed().as_secs_f64();
    json!({"mode":mode,"n":n,"order":k,"M":m.to_string(),"C":c.to_string(),
           "spin_moments":spin.iter().map(|v|v.iter().map(ToString::to_string).collect::<Vec<_>>()).collect::<Vec<_>>(),
           "B_weight_polynomials":polys.iter().map(|v|v.iter().map(ToString::to_string).collect::<Vec<_>>()).collect::<Vec<_>>(),
           "internal_seconds":elapsed,"stats":{
               "connected_sets":stats.connected_sets,"multisets":stats.multisets,
               "forest_shortcuts":stats.forest_shortcuts,"cache_hits":stats.cache_hits,
               "local_words":stats.local_words,"aggregated_support_orders":stats.aggregated,
               "dp_states":stats.dp_states,"dp_branches":stats.dp_branches}})
}

fn main()->Result<(),Box<dyn std::error::Error>>{
    let stdin=io::stdin();let mut stdout=io::BufWriter::new(io::stdout().lock());
    writeln!(stdout,"READY")?;stdout.flush()?;
    for line in stdin.lock().lines() {
        let line=line?;let mut tokens=line.split_whitespace();
        let mode=tokens.next().ok_or("mode")?;
        if mode=="quit"{break;}
        let n:usize=tokens.next().ok_or("n")?.parse()?;
        let k:usize=tokens.next().ok_or("order")?.parse()?;
        let count:usize=tokens.next().ok_or("count")?.parse()?;
        let mut edges=Vec::new();
        for _ in 0..count {
            edges.push((tokens.next().ok_or("a")?.parse()?,tokens.next().ok_or("b")?.parse()?,tokens.next().ok_or("J")?.parse()?));
        }
        assert!(tokens.next().is_none());
        writeln!(stdout,"{}",run(n,&edges,k,mode))?;stdout.flush()?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    // Independent global word enumeration (no connected sets, cache or DP).
    fn direct(n:usize,e:&[Edge],k:usize)->Poly {
        fn rec(e:&[Edge],pi:&mut [usize],k:usize,w:Int,out:&mut Poly) {
            if k==0{scaled_add(out,&from_perm(pi),w);return;}
            for &(a,b,j) in e {
                pi.swap(a,b);rec(e,pi,k-1,times(w,j),out);pi.swap(a,b);
            }
        }
        let mut out=vec![0;n+1];let mut perm=(0..n).collect::<Vec<_>>();
        rec(e,&mut perm,k,1,&mut out);out
    }
    fn fixtures(n:usize,e:&[Edge]){
        let c=3*e.iter().map(|e|e.2.abs()).sum::<Int>()+e.iter().map(|e|e.2).sum::<Int>();
        let (spin,poly,_)=connected(n,e,4,c);
        for i in 0..=4{assert_eq!(poly[i],direct(n,e,i));}
        let two=closed_two(n,e,c);
        assert_eq!(two,spin.iter().map(|m|m[..3].to_vec()).collect::<Vec<_>>());
    }
    #[test] fn signed_and_empty(){fixtures(2,&[(0,1,1)]);fixtures(2,&[(0,1,-1)]);fixtures(4,&[]);}
    #[test] fn triangle_wrap(){fixtures(6,&[(0,1,1),(1,2,-2),(0,2,3),(0,5,1),(4,5,-1)]);}
    #[test] fn disconnected_interleavings(){
        let e=[(0,1,1),(2,3,1)];fixtures(4,&e);
        let p=direct(4,&e,2);
        let identity=vec![1,4,6,4,1];let two=vec![1,0,2,0,1];
        let mut correct=vec![0;5];scaled_add(&mut correct,&identity,2);scaled_add(&mut correct,&two,2);
        let mut mutant=vec![0;5];scaled_add(&mut mutant,&identity,2);scaled_add(&mut mutant,&two,1);
        assert_eq!(p,correct);assert_ne!(p,mutant);
        assert_ne!(direct(4,&e,1),direct(4,&[(0,1,-1),(2,3,1)],1));
    }
    #[test] fn forest_shortcut(){
        let key=vec![(0,1,1),(1,2,1),(1,3,1),(3,4,1)];
        let actual=local_words(&key,5,4,&mut Stats::default());
        assert_eq!(actual,vec![24,0,0,0,0,24]);
    }
}
