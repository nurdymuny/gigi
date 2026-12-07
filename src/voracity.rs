//! Immutable prepared sparse recovery. Coordinates bind to the serialized QR
//! frame; batches commit atomically after complete validation.
mod solver;
use nalgebra::DMatrix as Matrix;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{collections::{BTreeMap,VecDeque}, fs, io::Write, path::{Path, PathBuf}, sync::{Arc, Mutex, OnceLock}};
const RCOND: f64 = 1e-12;
const CONDITION_LIMIT: f64 = 1e6;
const MAX_BYTES: u64 = 24 * 1024 * 1024;

#[derive(Clone, Serialize, Deserialize)]
struct Frame { version: u32, rows: usize, atoms: usize, q: Vec<Vec<f64>>, r: Vec<Vec<f64>>, rank: usize, condition: Option<f64> }
#[derive(Clone, Serialize, Deserialize)]
struct Observation { w: Vec<f64>, perpendicular: f64, norm2: f64, noise: f64 }
#[derive(Clone, Serialize, Deserialize)]
struct Batch { version: u32, frame: String, observations: Vec<Observation> }
#[derive(Clone)]
enum Cached { Frame(Arc<Frame>), Batch(Arc<Batch>) }
#[derive(Default)]
struct ObjectCache { entries: BTreeMap<PathBuf,Cached>, recency: VecDeque<PathBuf> }
impl ObjectCache {
    fn get(&mut self,path: &Path) -> Option<Cached> {
        let item=self.entries.get(path).cloned()?;
        self.recency.retain(|p|p.as_path()!=path);
        self.recency.push_back(path.to_path_buf());
        Some(item)
    }
    fn insert(&mut self,path: PathBuf,item: Cached) {
        self.entries.remove(&path);
        self.recency.retain(|p|p!=&path);
        while self.entries.len()>=32 {if let Some(oldest)=self.recency.pop_front() {self.entries.remove(&oldest);} else {break;}}
        self.recency.push_back(path.clone());
        self.entries.insert(path,item);
    }
    fn clear(&mut self) {self.entries.clear();self.recency.clear();}
}
static CACHE: OnceLock<Mutex<ObjectCache>> = OnceLock::new();
fn cache() -> &'static Mutex<ObjectCache> { CACHE.get_or_init(Default::default) }
fn remember(path: PathBuf, item: Cached) {
    let mut c=cache().lock().unwrap_or_else(|e| e.into_inner());
    c.insert(path,item);
}
pub fn clear_cache() { cache().lock().unwrap_or_else(|e| e.into_inner()).clear(); }
fn digest(bytes: &[u8]) -> String { format!("{:x}",Sha256::digest(bytes)) }
fn object_path(root: &Path, owner: &str, id: &str) -> Result<PathBuf,String> {
    if id.len()!=64 || !id.bytes().all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase()) { return Err("object id must be 64 lowercase hexadecimal characters".into()); }
    Ok(root.join("voracity-v1").join(format!("{}-{id}.json",digest(owner.as_bytes()))))
}
fn read_object<T: for<'a> Deserialize<'a>>(path: &Path, id: &str) -> Result<T,String> {
    if fs::metadata(path).map_err(|_|"prepared object not found in your workspace")?.len()>MAX_BYTES { return Err("prepared object exceeds size bound".into()); }
    let bytes=fs::read(path).map_err(|e|format!("read prepared object: {e}"))?;
    if digest(&bytes)!=id { return Err("prepared object checksum mismatch; restore or reprepare".into()); }
    serde_json::from_slice(&bytes).map_err(|e|format!("invalid prepared object: {e}"))
}
fn commit<T: Serialize>(root: &Path, owner: &str, object: &T) -> Result<String,String> {
    let bytes=serde_json::to_vec(object).map_err(|e|e.to_string())?;
    if bytes.len() as u64>MAX_BYTES { return Err("prepared object exceeds size bound".into()); }
    let id=digest(&bytes); let path=object_path(root,owner,&id)?;
    let parent=path.parent().unwrap(); fs::create_dir_all(parent).map_err(|e|e.to_string())?;
    if path.exists() {
        if fs::read(&path).map_err(|e|e.to_string())?!=bytes { return Err("existing prepared object is corrupt".into()); }
        return Ok(id);
    }
    let mut file=tempfile::NamedTempFile::new_in(parent).map_err(|e|e.to_string())?;
    file.write_all(&bytes).and_then(|_|file.as_file().sync_all()).map_err(|e|e.to_string())?;
    match file.persist_noclobber(&path) {
        Ok(_) => {},
        Err(e) if e.error.kind()==std::io::ErrorKind::AlreadyExists => {
            if fs::read(&path).map_err(|e|e.to_string())?!=bytes {return Err("concurrent object conflict".into());}
        },
        Err(e) => return Err(format!("commit prepared object: {}",e.error)),
    }
    #[cfg(unix)]
    fs::File::open(parent).and_then(|d|d.sync_all()).map_err(|e|format!("sync prepared directory: {e}"))?;
    Ok(id)
}
fn frame(root: &Path,owner: &str,id: &str) -> Result<Arc<Frame>,String> {
    let path=object_path(root,owner,id)?;
    if let Some(Cached::Frame(f))=cache().lock().unwrap_or_else(|e|e.into_inner()).get(&path) {return Ok(f.clone());}
    let f: Frame=read_object(&path,id)?;
    if f.version!=1 {return Err("unsupported prepared frame version; reprepare".into());}
    let f=Arc::new(f); remember(path,Cached::Frame(f.clone())); Ok(f)
}
fn batch(root: &Path,owner: &str,id: &str) -> Result<Arc<Batch>,String> {
    let path=object_path(root,owner,id)?;
    if let Some(Cached::Batch(b))=cache().lock().unwrap_or_else(|e|e.into_inner()).get(&path) {return Ok(b.clone());}
    let b: Batch=read_object(&path,id)?;
    if b.version!=1 {return Err("unsupported prepared batch version; reproject".into());}
    let b=Arc::new(b); remember(path,Cached::Batch(b.clone())); Ok(b)
}
fn matrix(rows: &[Vec<f64>]) -> Matrix<f64> { Matrix::from_fn(rows.len(),rows[0].len(),|i,j|rows[i][j]) }
fn rows(a: &Matrix<f64>) -> Vec<Vec<f64>> { (0..a.nrows()).map(|i|a.row(i).iter().copied().collect()).collect() }
fn finite_vector(v: &Value,name: &str) -> Result<Vec<f64>,String> {
    v.as_array().ok_or_else(||format!("{name} must be an array"))?.iter().map(|x|x.as_f64().filter(|x|x.is_finite()).ok_or_else(||format!("{name} must contain finite numbers"))).collect()
}
fn text<'a>(v: &'a Value,key: &str) -> Result<&'a str,String> { v[key].as_str().ok_or_else(||format!("{key} must be a string")) }
fn keys(v: &Value,allowed: &[&str]) -> Result<(),String> {
    for k in v.as_object().ok_or("request must be an object")?.keys() {if !allowed.contains(&k.as_str()) {return Err(format!("unknown request field '{k}'"));}}
    Ok(())
}
fn prepare(root: &Path,owner: &str,v: &Value) -> Result<Value,String> {
    keys(v,&["dictionary"])?;
    let data=v["dictionary"].as_array().ok_or("dictionary must be a matrix")?;
    if data.is_empty() || data.len()>4096 {return Err("dictionary requires 1..4096 rows".into());}
    let d: Vec<Vec<f64>>=data.iter().map(|r|finite_vector(r,"dictionary row")).collect::<Result<_,_>>()?;
    let p=d[0].len();
    if p==0 || p>64 || d.iter().any(|r|r.len()!=p) {return Err("dictionary requires 1..64 equal-length columns".into());}
    let d=matrix(&d);
    if d.column_iter().any(|c|(c.norm()-1.).abs()>1e-9) {return Err("dictionary columns must have unit Euclidean norm; normalize and retain the scale".into());}
    let (q,r)=d.qr().unpack(); let singular=r.clone().svd(false,false).singular_values;
    let largest=singular.max(); let rank=singular.iter().filter(|s|**s>RCOND*largest).count();
    let condition=if rank==p {Some(largest/singular.min())} else {None};
    let f=Frame{version:1,rows:q.nrows(),atoms:p,q:rows(&q),r:rows(&r),rank,condition};
    let id=commit(root,owner,&f)?; remember(object_path(root,owner,&id)?,Cached::Frame(Arc::new(f)));
    Ok(json!({"schema_version":"voracity-prepared-v1","frame":id,"rank":rank,"condition":condition}))
}
fn project(root: &Path,owner: &str,v: &Value) -> Result<Value,String> {
    keys(v,&["frame","observations","noise_bounds"])?;
    let id=text(v,"frame")?; let f=frame(root,owner,id)?;
    let observations=v["observations"].as_array().ok_or("observations must be a nonempty array")?;
    if observations.is_empty() || observations.len()>128 || observations.len()*f.rows>524288 {return Err("projection requires 1..128 observations and at most 524288 values".into());}
    let noise=if v.get("noise_bounds").is_some() {finite_vector(&v["noise_bounds"],"noise_bounds")?} else {vec![0.;observations.len()]};
    if noise.len()!=observations.len() || noise.iter().any(|x|*x<0.) {return Err("noise_bounds must match observations and be nonnegative".into());}
    let ys: Vec<Vec<f64>>=observations.iter().map(|y|finite_vector(y,"observation")).collect::<Result<_,_>>()?;
    // Entire batch validates before writing any observation.
    if ys.iter().any(|y|y.len()!=f.rows) {return Err("each observation must match the prepared row count".into());}
    let y=Matrix::from_fn(f.rows,ys.len(),|i,j|ys[j][i]); let q=matrix(&f.q);
    let w=q.transpose()*&y; let perpendicular=&y-&q*&w;
    let obs: Vec<Observation>=(0..ys.len()).map(|j|Observation{w:w.column(j).iter().copied().collect(),perpendicular:perpendicular.column(j).norm_squared(),norm2:y.column(j).norm_squared(),noise:noise[j]}).collect();
    if obs.iter().any(|o|!o.norm2.is_finite() || !o.perpendicular.is_finite() || o.w.iter().any(|x|!x.is_finite())) {return Err("observation exceeds numerical dynamic range".into());}
    let b=Batch{version:1,frame:id.into(),observations:obs}; let bid=commit(root,owner,&b)?;
    remember(object_path(root,owner,&bid)?,Cached::Batch(Arc::new(b)));
    Ok(json!({"frame":id,"batch":bid,"count":ys.len(),"projection_products":1}))
}
fn query(root: &Path,owner: &str,v: &Value) -> Result<Value,String> {
    keys(v,&["frame","batch","budget","method","kernel","detail"])?;
    let fid=text(v,"frame")?; let bid=text(v,"batch")?;
    let f=frame(root,owner,fid)?; let b=batch(root,owner,bid)?;
    if b.frame!=fid {return Err("observation batch belongs to a different frame; reproject it".into());}
    let budget=v["budget"].as_u64().filter(|k|*k<=4 && *k<=f.atoms as u64).ok_or("budget must be an integer 0..min(4, atoms)")? as usize;
    let method=v.get("method").map(|_|text(v,"method")).transpose()?.unwrap_or("v2");
    if !["v2","forward","forward_swap","backward","hybrid"].contains(&method) {return Err("unknown method".into());}
    let kernel=v.get("kernel").map(|_|text(v,"kernel")).transpose()?.unwrap_or("updated");
    if !["updated","refactor"].contains(&kernel) {return Err("kernel must be updated or refactor".into());}
    let detail=match v.get("detail") {None=>false,Some(x)=>x.as_bool().ok_or("detail must be boolean")?};
    let r=matrix(&f.r);
    let results: Vec<Value>=b.observations.iter().map(|o|solver::run(&f,&r,o,budget,method,kernel=="updated",detail)).collect::<Result<_,_>>()?;
    Ok(json!({"schema_version":"voracity-prepared-v1","frame":fid,"batch":bid,"kernel":kernel,"results":results}))
}
pub fn execute(root: &Path,owner: &str,action: &str,request: &Value) -> Result<Value,String> {
    match action {"prepare"=>prepare(root,owner,request),"project"=>project(root,owner,request),"query"=>query(root,owner,request),_=>Err("unknown Voracity operation".into())}
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn cache_keeps_hot_geometry_when_new_batches_arrive() {
        let item=Cached::Batch(Arc::new(Batch{version:1,frame:String::new(),observations:vec![]}));
        let mut cache=ObjectCache::default();
        for i in 0..32 {cache.insert(PathBuf::from(format!("{i:03}")),item.clone());}
        assert!(cache.get(Path::new("000")).is_some());
        cache.insert(PathBuf::from("032"),item.clone());
        assert!(cache.get(Path::new("000")).is_some());
        assert!(cache.get(Path::new("001")).is_none());
        assert_eq!(cache.entries.len(),32);
        cache.insert(PathBuf::from("000"),item);
        assert_eq!(cache.entries.len(),32);
    }
}
