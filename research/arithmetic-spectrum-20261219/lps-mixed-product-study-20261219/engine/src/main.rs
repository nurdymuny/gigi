#![allow(dead_code)]
mod walks;
use std::{env, fs};
use walks::WeightedWalkGraph;

fn main() {
    let a: Vec<_> = env::args().collect();
    assert!(a.len() == 3 || a.len() == 4);
    let length = if a.len() == 4 { a[3].parse::<usize>().unwrap() } else { 40 };
    assert!(length >= 1 && length <= 40);
    let input = fs::read_to_string(&a[1]).unwrap();
    let mut tok = input.split_whitespace().map(|s| s.parse::<u64>().unwrap());
    let n = tok.next().unwrap();
    let degree = tok.next().unwrap();
    let root = tok.next().unwrap();
    let _previous_length = tok.next().unwrap();
    let mut edges = Vec::new();
    let mut degrees = vec![0; n as usize];
    while let Some(u) = tok.next() {
        let v = tok.next().unwrap();
        assert!(u < v && v < n);
        degrees[u as usize] += 1;
        degrees[v as usize] += 1;
        edges.push((u, v, 1));
    }
    assert!(degrees.iter().all(|&d| d == degree));
    assert!(edges.windows(2).all(|e| e[0] < e[1]));
    let v: Vec<_> = (0..n).collect();
    let g = WeightedWalkGraph::from_edges(&v, edges.iter().copied()).unwrap();
    let cfg = fs::read_to_string(&a[2]).unwrap();
    let vals: Vec<usize> = cfg.split_whitespace().map(|s| s.parse().unwrap()).collect();
    assert_eq!(vals.len(), n as usize + 2);
    let c = vals[0];
    let target = vals[1] as u64;
    assert_ne!(target, root);
    let labels = &vals[2..];
    let (counts, targets) = g.counts_by_class_through(root, labels, c, &[root, target], length);
    for (j, &id) in [root, target].iter().enumerate() {
        let previous = g.counts_through(root, id, length).unwrap();
        for (k, item) in previous.iter().enumerate() {
            assert_eq!(*item, targets[k][j]);
        }
    }
    let edge = edges.iter().find(|e| e.0 == root || e.1 == root).unwrap();
    let neighbor = if edge.0 == root { edge.1 } else { edge.0 } as usize;
    let mut mutated = labels.to_vec();
    assert_ne!(mutated[neighbor], labels[root as usize]);
    mutated[neighbor] = labels[root as usize];
    let (bad, _) = g.counts_by_class_through(root, &mutated, c, &[root], 1);
    let original = &counts[1];
    assert_eq!(bad[1][labels[root as usize]], &original[labels[root as usize]] + 1_u64);
    assert_eq!(bad[1].iter().sum::<num_bigint::BigUint>(), original.iter().sum::<num_bigint::BigUint>());
    for (k, row) in counts.iter().enumerate() {
        for (j, val) in row.iter().enumerate() {
            if j > 0 { print!(","); }
            print!("{val}");
        }
        println!(",{},{}", targets[k][0], targets[k][1]);
    }
}
