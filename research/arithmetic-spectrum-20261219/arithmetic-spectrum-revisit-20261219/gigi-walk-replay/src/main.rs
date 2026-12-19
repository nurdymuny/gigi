#![allow(dead_code)]

mod walks;

use std::collections::{BTreeMap, BTreeSet};
use walks::WeightedWalkGraph;

fn gcd(mut a: u64, mut b: u64) -> u64 {
    while b != 0 {
        (a, b) = (b, a % b);
    }
    a
}

fn units(n: u64) -> Vec<u64> {
    (0..n).filter(|&v| gcd(v, n) == 1).collect()
}

fn original_generators(n: u64, source: &[u64]) -> Vec<u64> {
    let mut result = BTreeSet::new();
    for &s in source {
        let inv = (1..n).find(|v| s * v % n == 1).unwrap();
        result.insert(s);
        result.insert(inv);
    }
    result.into_iter().collect()
}

fn graph(n: u64, gens: &[u64]) -> WeightedWalkGraph {
    let verts = units(n);
    let mut counts: BTreeMap<(u64,u64),u64> = BTreeMap::new();
    for &u in &verts {
        for &s in gens {
            let v = u * s % n;
            assert!(verts.binary_search(&v).is_ok());
            *counts.entry((u,v)).or_default() += 1;
        }
    }
    for (&(u,v), count) in &counts {
        assert_eq!(Some(count), counts.get(&(v,u)));
    }
    for &u in &verts {
        assert_eq!(counts.iter().filter(|((a,_),_)| *a == u).map(|(_,c)| *c).sum::<u64>(), gens.len() as u64);
    }
    WeightedWalkGraph::from_edges(&verts, counts.into_iter().filter_map(|((u,v),c)| (u <= v).then_some((u,v,c)))).unwrap()
}

fn main() {
    println!("N,modulus,vertices,degree,length,closed_count");
    for (n, primes, gens) in [
        (6_u64, vec![3_u64], vec![5_u64]),
        (30, vec![3,5], vec![7,11]),
        (210, vec![3,5,7], vec![11,17,19]),
        (2310,vec![3,5,7,11],vec![13,17,19,29]),
    ] {
        let generators = original_generators(n, &gens);
        let max_dim = primes.iter().map(|p| (p-2) as usize).product::<usize>();
        for mask in 0..(1usize<<primes.len()) {
            let m = primes.iter().enumerate().filter(|(i,_)| (mask & (1<<i)) != 0).map(|(_,p)| *p).product::<u64>();
            let walk_graph = graph(m,&generators);
            let counts = walk_graph.counts_through(1%m,1%m,2*max_dim).unwrap();
            for (length,count) in counts.iter().enumerate() {
                println!("{n},{m},{},{},{length},{count}",units(m).len(),generators.len());
            }
        }
    }
    // Planted omitted loop in the modulo-five projection of N=30.
    let full = original_generators(30,&[7,11]);
    let mut altered = full.clone();
    altered.retain(|s| s%5 != 1);
    assert_eq!(full.len()-altered.len(),1);
    let before = graph(5,&full).counts_through(1,1,2).unwrap();
    let after = graph(5,&altered).counts_through(1,1,2).unwrap();
    assert_ne!(before[1],after[1]);
    eprintln!("MUTATION N=30 modulus=5 length=1 full={} mutated={}",before[1],after[1]);
}
