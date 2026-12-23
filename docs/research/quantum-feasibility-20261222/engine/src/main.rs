// Adapter around the byte-identical published GIGI walk primitive.
#![allow(dead_code)]
mod walks_original;

use num_bigint::BigInt;
use std::io::{self, Read};
use walks_original::WeightedWalkGraph;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input)?;
    let mut input = input.split_whitespace();
    let n: usize = input.next().ok_or("missing dimension")?.parse()?;
    let k: usize = input.next().ok_or("missing degree")?.parse()?;
    let entries: Vec<i64> = input.map(str::parse).collect::<Result<_, _>>()?;
    if n == 0 || entries.len() != n * n || k > 50 {
        return Err("invalid dimensions".into());
    }
    let mut edges = Vec::new();
    for i in 0..n {
        for j in i..n {
            let v = entries[i*n+j];
            if v != entries[j*n+i] {
                return Err("matrix is not symmetric".into());
            }
            if v > 0 {
                edges.push((i as u64, j as u64, v as u64));
                edges.push(((i+n) as u64, (j+n) as u64, v as u64));
            } else if v < 0 {
                edges.push((i as u64, (j+n) as u64, v.unsigned_abs()));
                if i != j {
                    edges.push(((i+n) as u64, j as u64, v.unsigned_abs()));
                }
            }
        }
    }
    let vertices: Vec<u64> = (0..(2*n) as u64).collect();
    let graph = WeightedWalkGraph::from_edges(&vertices, edges)?;
    let mut traces = vec![BigInt::from(0); k+1];
    for i in 0..n as u64 {
        let plus = graph.counts_through(i, i, k)?;
        let minus = graph.counts_through(i, i+n as u64, k)?;
        for d in 0..=k {
            traces[d] += BigInt::from(plus[d].clone()) - BigInt::from(minus[d].clone());
        }
    }
    println!("{}", traces.iter().map(ToString::to_string).collect::<Vec<_>>().join(" "));
    Ok(())
}
