"""Shared AN1 generator and B0 mini-pool scorer; amendment 1. No query truth input."""
from collections import Counter
import numpy as np

MASS = dict(C=12.0, H=1.00782503207, N=14.0030740048, O=15.99491461956, S=31.97207100)
OPS = {
    "hydroxylation": (dict(O=1), ["[CX4;!H0:1]>>[C:1]O", "[c;H1:1]>>[c:1]O"]),
    "dehydroxylation": (dict(O=-1), ["[#6:1][OX2H1]>>[#6:1]"]),
    "methylation": (dict(C=1, H=2), ["[OX2H1:1]>>[O:1]C", "[NX3;H1,H2;!$(NC=O):1]>>[N:1]C"]),
    "demethylation": (dict(C=-1, H=-2), ["[#6:2][OX2:1][CH3]>>[#6:2][O:1]", "[NX3:1][CH3]>>[N:1]"]),
    "reduction": (dict(H=2), ["[C:1]=[C:2]>>[C:1][C:2]", "[#6:1]=[O:2]>>[#6:1][O:2]"]),
    "acetylation": (dict(C=2, H=2, O=1), ["[OX2H1:1]>>[O:1]C(C)=O"]),
    "deacetylation": (dict(C=-2, H=-2, O=-1), ["[O:1]C(=O)[CH3]>>[O:1]"]),
}
TOP_PARENTS, CAP, PPM = 5, 50, 10.0


def delta(d):
    return sum(MASS[e] * n for e, n in d.items())


def neutral_masses(rows, adducts):
    masses, skipped = [], Counter()
    for r in rows:
        a = adducts.get(r['adduct'])
        if a is None:
            skipped['unknown_adduct'] += 1; continue
        mode = str(r['ionization_mode']).lower()
        polarity = 1 if mode in ('positive', 'pos', '1') else -1 if mode in ('negative', 'neg', '-1') else 0
        if polarity == 0:
            skipped['unknown_polarity'] += 1; continue
        n, charge, delta, sign = a
        if polarity != sign:
            skipped['polarity_mismatch'] += 1; continue
        mass = (float(r['precursor_mz'])*charge-delta)/n
        if not np.isfinite(mass) or mass <= 0:
            skipped['invalid_mass'] += 1; continue
        masses.append(mass)
    return np.asarray(masses, float), dict(skipped)


def merged_logits(group, z):
    start = group.start + group.singles
    stop = start + group.merges
    if group.merges < 1 or start < 0 or stop > len(z):
        raise ValueError('merged view bounds invalid')
    result = np.asarray(z[start:stop], np.float64).mean(axis=0)
    if not np.isfinite(result).all():
        raise ValueError('nonfinite merged predictions')
    return result


def generate_arms(channel, group, z, arm_i_ids, arm_ii_ids):
    left = channel.generate_for_group(group, z, arm_i_ids)
    right = channel.generate_for_group(group, z, arm_ii_ids)
    return left, right


class Channel:
    def __init__(self, pool_meta, pool_fp, pool_frag_mass, pool_frag_off, bits, np_keys, helpers, package, nbits):
        from rdkit import RDLogger
        from rdkit.Chem import AllChem
        RDLogger.DisableLog("rdApp.*")
        self.pool, self.fp, self.fm, self.fo, self.bits = pool_meta, pool_fp, pool_frag_mass, pool_frag_off, bits
        src, key = pool_meta.src.to_numpy(), pool_meta.key.to_numpy()
        self.lib = np.flatnonzero((src == 1) & ~np.isin(key, list(np_keys)))
        self.lib_mass = pool_meta.mass.to_numpy(float)[self.lib]
        self.rx = {op: [AllChem.ReactionFromSmarts(s) for s in sm] for op, (_, sm) in OPS.items()}
        self.helpers, self.package, self.nbits = helpers, package, nbits

    def generate(self, zq, measured, listed):
        from rdkit import Chem
        chem, canon = self.helpers.chem, self.helpers.canonicalize
        seen, prods, queue = set(listed), [], []
        for oi, (op, (d, _)) in enumerate(OPS.items()):
            dm = delta(d)
            cand = set()
            for m in measured:
                t = m - dm
                lo = np.searchsorted(self.lib_mass, t - PPM * 1e-6 * m)
                hi = np.searchsorted(self.lib_mass, t + PPM * 1e-6 * m, side="right")
                cand.update(range(int(lo), int(hi)))
            if not cand:
                continue
            pids = self.lib[np.array(sorted(cand))]
            f = np.unpackbits(np.asarray(self.fp[pids]), axis=1)[:, :self.nbits].astype(np.float64)
            sc = f @ zq
            o = np.lexsort((pids, -sc))[:TOP_PARENTS]
            queue += [(-float(sc[k]), oi, int(pids[k]), op) for k in o]
        for _, _, p, op in sorted(queue):
            mol = Chem.MolFromSmiles(self.pool.smiles.iloc[p])
            if mol is None:
                continue
            for r in self.rx[op]:
                for prod in r.RunReactants((mol,)):
                    pm = prod[0]
                    try:
                        Chem.SanitizeMol(pm)
                        smi = chem.standardize_smiles(Chem.MolToSmiles(pm))
                    except Exception:
                        continue
                    if not smi:
                        continue
                    props = chem.mol_props(smi)
                    if props is None or not any(abs(props[1] - m) / m * 1e6 <= PPM for m in measured):
                        continue
                    ident = canon(smi)
                    if not ident or ident in seen:
                        continue
                    seen.add(ident)
                    prods.append(dict(smiles=smi, identity=ident, op=op, parent=p))
                    if len(prods) >= CAP:
                        return prods
        return prods

    def generate_for_group(self, group, z, listed):
        measured, skipped = neutral_masses(group.rows, self.helpers.chem.ADDUCTS)
        return self.generate(merged_logits(group, z), measured, listed), skipped

    def rank_group(self, group, z, e, base_pids, base_ids, details=False):
        prods, skipped = self.generate_for_group(group, z, base_ids)
        result = self.rank_products(group, z, e, base_pids, prods)
        result['generation_skipped'] = skipped
        if details:
            return result
        return result['ranking'], result['smiles'], len(prods)

    def rank_products(self, group, z, e, base_pids, prods):
        """Unchanged B0 mini-pool scoring, with full evidence for parity."""
        import pandas as pd
        import inference_adapter as IA
        from baseline_head import score_ensemble, stable_order
        chem, frag = self.helpers.chem, self.helpers.frag
        rows, fps, frags = [], [], []
        for p in base_pids:
            p = int(p)
            rows.append((self.pool.smiles.iloc[p], float(self.pool.mass.iloc[p]), self.pool.formula.iloc[p]))
            fps.append(np.asarray(self.fp[p]))
            frags.append(np.asarray(self.fm[self.fo[p]:self.fo[p + 1]], np.float64))
        for d in prods:
            rec = chem.struct_record(d["smiles"], self.bits)
            if rec is None:
                continue
            rows.append((d["smiles"], float(rec["mass"]), rec["formula"]))
            fps.append(rec["fp"])
            frags.append(np.asarray(frag.fragments_for_smiles(d["smiles"]), np.float64))
        if not rows:
            return dict(product_identities=[p['identity'] for p in prods], candidate_identities=[],
                        raw_base8=np.empty((0,8)), base8=np.empty((0,8)), baseline=np.empty(0),
                        scores=np.empty(0), ranking=[], smiles=[])
        order = np.argsort([r[1] for r in rows], kind="stable")
        mp = pd.DataFrame([rows[i] for i in order], columns=["smiles", "mass", "formula"])
        off = np.r_[0, np.cumsum([len(frags[i]) for i in order])].astype(np.int64)
        assets = IA.CandidateAssets(mp, np.stack([fps[i] for i in order]),
                                    np.concatenate([frags[i] for i in order]).astype(np.float32) if off[-1] else np.zeros(0, np.float32),
                                    off, self.nbits)
        keep = IA.mass_candidates
        IA.mass_candidates = lambda masses, observed: np.arange(len(masses), dtype=np.int64)
        try:
            ev = IA.build_evidence(group, z, e, assets, self.helpers)
        finally:
            IA.mass_candidates = keep
        s = score_ensemble(self.package, ev.base8, ev.baseline)
        o = stable_order(s, ev.identities)
        return dict(product_identities=[p['identity'] for p in prods],
                    candidate_identities=list(ev.identities), raw_base8=ev.raw_base8,
                    base8=ev.base8, baseline=ev.baseline, scores=s,
                    ranking=[ev.identities[k] for k in o],
                    smiles=[str(mp.iloc[int(ev.pids[k])].smiles) for k in o])
