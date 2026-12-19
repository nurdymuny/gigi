#![allow(dead_code)]
mod walks;

use std::{env, fs};
use walks::WeightedWalkGraph;

fn main() {
    let args: Vec<_> = env::args().collect();
    assert!(args.len() == 2 || args.len() == 3);
    let input = fs::read_to_string(&args[1]).unwrap();
    let mut tokens = input.split_whitespace().map(|t| t.parse::<u64>().unwrap());
    let n = tokens.next().unwrap();
    let d = tokens.next().unwrap();
    let root = tokens.next().unwrap();
    let len = tokens.next().unwrap() as usize;
    let vertices: Vec<_> = (0..n).collect();
    let mut edges = Vec::new();
    let mut degrees = vec![0u64; n as usize];
    while let Some(u) = tokens.next() {
        let v = tokens.next().unwrap();
        assert!(u < v && v < n);
        degrees[u as usize] += 1;
        degrees[v as usize] += 1;
        edges.push((u, v, 1));
    }
    assert!(degrees.iter().all(|v| *v == d));
    assert!(edges.windows(2).all(|e| e[0] < e[1]));
    let g = WeightedWalkGraph::from_edges(&vertices, edges.iter().copied()).unwrap();
    if args.len() == 3 {
        assert_eq!(args[2], "mutation");
        let remove = edges.iter().position(|e| e.0 == root || e.1 == root).unwrap();
        edges.remove(remove);
        let mutant = WeightedWalkGraph::from_edges(&vertices, edges).unwrap();
        let before = g.counts_through(root, root, 2).unwrap();
        let after = mutant.counts_through(root, root, 2).unwrap();
        assert_eq!(before[2], d.into());
        assert_eq!(after[2], (d - 1).into());
        println!("{} {}", before[2], after[2]);
        return;
    }
    let counts = g.counts_through(root, root, len).unwrap();
    for value in counts {
        println!("{value}");
    }
}
