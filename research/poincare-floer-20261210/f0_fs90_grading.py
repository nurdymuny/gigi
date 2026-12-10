"""F0/F2 prediction: Fintushel-Stern (1990) Theorem 3.9, mu(alpha) = -R(e) - 3 (mod 8), with R(e) from eq. (3.8),
for Sigma(2,3,5). Rotation numbers (1,1,1) and (1,1,3); e = sum l_i a/a_i (mod 2a), a = 30. Also e^2/4a (mod 1),
which identifies each representation with a Chern-Simons value. Writes f0_fs90_grading.json."""
import json
from pathlib import Path

from mpmath import mp, mpf, cot, sin, pi

mp.dps = 40
A, a = (2, 3, 5), 30


def R(e):
    m = sum(1 for ai in A if e % ai)
    s = mpf(0)
    for ai in A:
        if e % ai:
            s += mpf(2) / ai * sum(cot(pi * a * k / ai**2) * cot(pi * k / ai) * sin(pi * e * k / ai) ** 2 for k in range(1, ai))
    return mpf(2) * e**2 / a - 3 + m + s


out = {}
for name, l in (("alpha", (1, 1, 1)), ("beta", (1, 1, 3))):
    e = sum(li * a // ai for li, ai in zip(l, A)) % (2 * a)
    r = R(e)
    out[name] = dict(rotation_numbers=l, e=e, cs_e2_over_4a_mod1=f"{e*e % (4*a)}/{4*a}", R=mp.nstr(r, 30),
                     mu_FS=int(mp.nint((-r - 3) % 8)), mu_reversed=int(mp.nint((-3 - (-r - 3)) % 8)))
Path(__file__).with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
