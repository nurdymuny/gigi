// Re-tabulate the stored full paths only. No formula generation or path search.
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";

const bytes = readFileSync(new URL("../how-wide/data/supplement/chains.json", import.meta.url));
assert.equal(createHash("sha256").update(bytes).digest("hex"),
  "5efc790487cec531968412d3ec30c86fbb9e874ec91c6b5455854e225eed11e5");
const {chains} = JSON.parse(bytes);
let expected = [1];
console.log("s,paths,hits,turns,stationary,detours,complement,length_counts_0_2_4_etc");
for (let s = 2; s <= 8; s++) {
  const paths = chains[s].full.paths;
  const h = 1 << (s - 1);
  const low = (1 << s) - 1;
  const counts = Array(s).fill(0);
  const used = new Set();
  let hits = 0, stationary = 0, detours = 0, complement = 0;
  assert.equal(paths.length, h);
  for (const p of paths) {
    for (const v of p) {
      assert(!used.has(v));
      used.add(v);
    }
    const at = [];
    for (let i = 1; i <= s; i++) {
      const prefix = (1 << i) - 1;
      const indices = p.map((v, j) => j).filter(j =>
        (p[j] >> (2*s)) === 1 && (p[j] & prefix) === prefix &&
        ((p[j] >> s) & low) < (1 << (i-1)));
      assert.equal(indices.length, 1);
      hits++;
      at.push(indices[0]);
    }
    const x = (p[at[0]] >> 1) & (h-1);
    const y = (p[at.at(-1)] >> s) & (h-1);
    assert.equal(x ^ y, h-1);
    complement++;
    const distance = at.at(-1) - at[0];
    assert(distance >= 0 && distance % 2 === 0 && distance <= 2*(s-1));
    counts[distance/2]++;
    for (let i = 1; i < s; i++) {
      const v = p[at[i-1]], a = 1 << i, b = 1 << (s+i-1);
      const actual = p.slice(at[i-1], at[i]+1);
      if (v & a) {
        assert.deepEqual(actual, [v]);
        stationary++;
      } else {
        assert.deepEqual(actual, [v, v ^ b, v ^ b ^ a]);
        detours++;
      }
    }
  }
  const prev = expected;
  expected = counts.map((_,j) => (prev[j-1] ?? 0) + (prev[j] ?? 0));
  assert.deepEqual(counts, expected);
  assert.equal(stationary, detours);
  console.log([s, paths.length, hits, stationary+detours, stationary, detours,
    complement, counts.join(" ")].join(","));
}
