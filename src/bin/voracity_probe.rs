//! JSON-lines benchmark driver. Identical library path to the HTTP endpoint.
use std::{io::{self,BufRead},path::PathBuf,time::Instant};
use serde_json::{json,Value};
fn main() {
    let root=PathBuf::from(std::env::args().nth(1).expect("data directory argument"));
    for line in io::stdin().lock().lines() {
        let output=(|| -> Result<Value,String> {
            let v:Value=serde_json::from_str(&line.map_err(|e|e.to_string())?).map_err(|e|e.to_string())?;
            if v["action"]=="clear_cache" {gigi::voracity::clear_cache();return Ok(json!({"cleared":true}));}
            if v["action"]=="serialize" {
                let repeat=v["repeat"].as_u64().unwrap_or(1).clamp(1,10000);
                let value=&v["request"];let mut samples=Vec::new();let mut bytes=0;
                for _ in 0..repeat {let start=Instant::now();let encoded=serde_json::to_vec(std::hint::black_box(value)).map_err(|e|e.to_string())?;bytes=std::hint::black_box(encoded.len());samples.push(start.elapsed().as_secs_f64());}
                return Ok(json!({"bytes":bytes,"seconds":samples}));
            }
            let repeat=v["repeat"].as_u64().unwrap_or(1).clamp(1,10000);
            let mut samples=Vec::new();let mut result=Value::Null;
            for _ in 0..repeat {let start=Instant::now();result=gigi::voracity::execute(&root,"owner",v["action"].as_str().ok_or("action missing")?,&v["request"])?;samples.push(start.elapsed().as_secs_f64());}
            Ok(json!({"result":result,"seconds":samples}))
        })();
        println!("{}",match output {Ok(v)=>v,Err(e)=>json!({"error":e})});
    }
}
