"""Read-only verification of the addendum receipts against the archived study.

Re-derives from the receipts and the archive alone:
  - every receipt's input hashes;
  - the archived contrasts, and the first- and next-order formulas from the couplings;
  - the spin-sector moments' sums against the archived parity-block moments;
  - every frozen-U and certified-incumbent decision, by re-running the registered certificate (../screens.py);
  - every exact incumbent U_r, recomputed from its stored binary64 vector with an independent Hamiltonian builder.
Writes verification.json (refusing to replace a different one)."""
import hashlib
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(STUDY))
sys.path.insert(0, str(HERE))
import screens as SC  # noqa: E402
from addendum_common import next_order_terms, hafnian  # noqa: E402  (formula terms are recomputed from the couplings)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def certify(m, T):
    for k in SC.LADDER:
        if SC.power(m, k, T):
            return dict(order=k, method="power")
        if SC.christoffel(m, k, T)["excluded"]:
            return dict(order=k, method="atom_removal")
    return None


def half_filling_ham(n, edges):                       # independent builder: H on popcount n/2, as a dict of rows
    st = [b for b in range(1 << n) if bin(b).count("1") == n // 2]
    pos = {b: i for i, b in enumerate(st)}
    rows = [dict() for _ in st]
    for i, b in enumerate(st):
        for p, q, J in edges:
            if ((b >> p) & 1) == ((b >> q) & 1):
                rows[i][i] = rows[i].get(i, 0) + J
            else:
                rows[i][i] = rows[i].get(i, 0) - J
                j = pos[b ^ (1 << p) ^ (1 << q)]
                rows[j][i] = rows[j].get(i, 0) + 2 * J
    return rows


archive = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))["rows"]
by_id = {c["id"]: c for c in archive}
current = {p.name: sha(p) for p in (STUDY / "results.json", STUDY / "statevectors-trotter.npz", STUDY / "screens.py")}
checks = {}

receipts = {name: load(name) for name in ("identities.json", "spin-moments.json", "frozen-u-certificates.json",
                                           "certified-incumbents.json", "seed-spin.json")}
checks["input_hashes_match"] = all(r["inputs"] == current for r in receipts.values())

# identities
ok = 0
for o in receipts["identities.json"]["rows"]:
    c = by_id[o["id"]]
    mp = list(map(int, c["sectors"]["1"]["screen"]["m"]))
    mm = list(map(int, c["sectors"]["-1"]["screen"]["m"]))
    k = c["n"] // 2
    w = {(min(p, q), max(p, q)): J for p, q, J in c["edges"]}
    nxt = next_order_terms(c["n"], c["edges"], o["shift_M"])
    ok += all([
        o["contrast"]["archived_m_plus_minus_m_minus"] == [str(a - b) for a, b in zip(mp, mm)],
        o["contrast"]["trace_Zn_A_j"] == o["contrast"]["archived_m_plus_minus_m_minus"],
        (-4) ** k * math.factorial(k) * hafnian(list(range(c["n"])), w) == mp[k] - mm[k],
        nxt["predicted"] == mp[k + 1] - mm[k + 1] and str(nxt["predicted"]) == o["next_order"]["predicted"],
        o["spin_parity"]["holds"]])
checks["identities_rows_verified"] = ok

# spin moments against the archived parity blocks
sm = {o["id"]: o for o in receipts["spin-moments.json"]["rows"]}
checks["spin_moment_sums_match_archive"] = sum(
    all([sum(int(sm[i]["spin_sector_moments"][str(S)][j]) for S in sm[i]["parity_block_spins"][s]) for j in range(13)]
        == list(map(int, by_id[i]["sectors"][s]["screen"]["m"])) for s in ("1", "-1")) for i in sm)

# frozen-U decisions, re-run on the recorded exact moments
agree = 0
for o in receipts["frozen-u-certificates.json"]["rows"]:
    T = F(o["threshold_T"])
    m = sm[o["id"]]
    spin_ok = all(certify(list(map(int, m["spin_sector_moments"][str(e["S"])])), T) == e["certificate"] for e in o["spin_sectors"])
    nested_ok = all(certify(list(map(int, m["Sz_sector_traces"][str(e["Sz"])])), T) == e["certificate"] for e in o["nested"])
    agree += spin_ok and nested_ok
checks["frozen_u_decisions_reproduced"] = agree
fz = receipts["frozen-u-certificates.json"]["summary"]["excluded"]
checks["frozen_u_states"] = dict(fz)

# certified incumbents: recompute every U_r from its stored vector, then re-run the rival and spin decisions
good, valid, totals = 0, 0, {}
for o in receipts["certified-incumbents.json"]["rows"]:
    c = by_id[o["id"]]
    Hrows = half_filling_ham(c["n"], c["edges"])
    u = F(o["trial_bound_u"])
    m = sm[o["id"]]
    k = c["n"] // 2
    for s in o["steps"]:
        a = [F(float.fromhex(h)) for h in s["vector_real_hex"]]
        b = [F(float.fromhex(h)) for h in s["vector_imag_hex"]]
        num = sum(a[i] * sum(v * a[j] for j, v in Hrows[i].items()) + b[i] * sum(v * b[j] for j, v in Hrows[i].items())
                  for i in range(len(a)))
        rq = num / (sum(x * x for x in a) + sum(x * x for x in b))
        Ur = min(u, rq)
        T = F(o["shift_M"]) - Ur
        rival = certify(list(map(int, c["sectors"][o["rival"]]["screen"]["m"])), T)
        spins = [S for S in range(k + 1) if certify(list(map(int, m["spin_sector_moments"][str(S)])), T) is not None]
        good += (str(rq) == s["rayleigh_quotient"] and str(Ur) == s["U_r"] and rival == s["rival_certificate"]
                 and spins == s["spins_excluded"])
        valid += float(Ur) >= min(c["sectors"]["1"]["floor"], c["sectors"]["-1"]["floor"]) - 1e-9
        t = totals.setdefault(s["r"], [0, 0])
        t[0] += rival is not None
        t[1] += sum(int(m["spin_dims"][str(S)]) for S in spins)
checks["certified_incumbent_steps_reproduced"] = good
checks["certified_incumbent_bounds_valid"] = valid
checks["certified_incumbent_totals"] = {f"r={r}": dict(rivals_excluded=v[0], sector_jobs=48 - v[0], spin_states_excluded=v[1])
                                        for r, v in sorted(totals.items())}
steps = sum(len(o["steps"]) for o in receipts["certified-incumbents.json"]["rows"])
checks["passed"] = (checks["input_hashes_match"] and ok == 24 and checks["spin_moment_sums_match_archive"] == 24
                    and agree == 24 and good == steps and valid == steps)

raw = (json.dumps(dict(status="read-only verification of the addendum receipts", inputs=current, checks=checks), indent=1) + "\n").encode()
path = HERE / "verification.json"
if path.exists():
    assert path.read_bytes() == raw, "verification.json differs"
else:
    path.write_bytes(raw)
print(json.dumps(checks, indent=1))
