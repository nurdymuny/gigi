// Private extension of the GIGI exact walk primitive. The per-step
// propagation is identical to counts_through; only the output aggregation
// differs. This is not a deployed engine verb.
impl WeightedWalkGraph {
    pub fn counts_by_class_through(
        &self,
        source: u64,
        classes: &[usize],
        class_count: usize,
        targets: &[u64],
        max_len: usize,
    ) -> (Vec<Vec<BigUint>>, Vec<Vec<BigUint>>) {
        assert_eq!(classes.len(), self.vertices.len());
        assert!(classes.iter().all(|&c| c < class_count));
        let source = vertex_position(&self.vertex_index, source).unwrap();
        let targets: Vec<_> = targets.iter().map(|id| vertex_position(&self.vertex_index, *id).unwrap()).collect();
        let mut current = vec![BigUint::default(); self.rows.len()];
        current[source] = 1_u64.into();
        let mut by_class = Vec::with_capacity(max_len + 1);
        let mut by_target = Vec::with_capacity(max_len + 1);
        for len in 0..=max_len {
            let mut totals = vec![BigUint::default(); class_count];
            for (&class_id, count) in classes.iter().zip(&current) {
                totals[class_id] += count;
            }
            by_class.push(totals);
            by_target.push(targets.iter().map(|&i| current[i].clone()).collect());
            if len == max_len {
                break;
            }
            let mut next = vec![BigUint::default(); self.rows.len()];
            for (row, count) in self.rows.iter().zip(&current) {
                if count.bits() != 0 {
                    for (&destination, multiplicity) in row {
                        next[destination] += count * multiplicity;
                    }
                }
            }
            current = next;
        }
        (by_class, by_target)
    }
}
