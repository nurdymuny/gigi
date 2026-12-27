# Receipts: the Berger tower on a complex ray (26 December 2026)

The note is [The Berger Tower on a Complex Ray](../../docs/research/the-tower-on-the-complex-ray-2026-12-26.md).

- **Method.** `scripts/lowest_note_berger_tower_ray.py` evaluates the block formula of `scripts/lowest_note_berger_tower.py`
  at complex stretch without conjugating t (complex-symmetric sector matrices, left eigenvectors, principal square
  roots), with the zero-regulator profile and its z-derivative. `scripts/lowest_note_berger_tower_ray_driver.py` sums the
  zero-regulator block series D = -(13/12) beta_0 + (1/2) d_z beta_2 + sum_N N (B_N - beta_0), with beta_0, d_z beta_0 and
  d_z beta_2 fitted over N from about 12|t| to 40|t| and two fit windows compared.
- **Checks.** `series_check.log` (`..._ray_driver.py validate COEFFICIENTS.txt`): agreement with the 36 certified Taylor
  coefficients at real and complex t (1e-7 where their own truncation allows), and with the deep tower readings at
  t = 10, 30, 100 (2e-6, 2e-3, 4e-2). The coefficient file is not part of this repository.
- **The ray.** `ray_points.json` and `ray_points.log` (`..._ray_driver.py ray ray_points.json 0.75,...,0.003`): D and
  Y = K + eta^(3/2) D at 25 points of eta = r exp(2 pi i/3). Points whose window spread exceeds 5% of |Y| (r < 0.012) are
  not used.
- **The integrals.** `ray_integral.log` (`..._ray_integral.py ray_points.json`): R = 0.034 (0.0344 with F held below
  r = 0.012, 0.0336 with the continued large-t form) and ||Z||_E = 0.187, with the check of the continued large-t form
  against the computed ray points. These are computed values, not enclosures.

| file | SHA-256 |
| --- | --- |
| `scripts/lowest_note_berger_tower_ray.py` | `55e404dabd19d50a5baeea247ee0042e690863a50aeeeea965c45f46f7842367` |
| `scripts/lowest_note_berger_tower_ray_driver.py` | `aeb5741d4d5ae88324794be86d30940bb4f9dd318f0c7a9f50f67a7f7b9f2a35` |
| `scripts/lowest_note_berger_tower_ray_integral.py` | `7348a9bd47ead7651a1126674a2b2a6360e0f9bd9cfdfa86df30b89a48175e92` |
| `research/berger-tower-ray-20261226/series_check.log` | `9e3db545a77f5a7f8926061a2e20e06286052d61580ac1efb2ed932c56ad6929` |
| `research/berger-tower-ray-20261226/ray_points.json` | `4441b101a8c8b393e7e3e5a3f1d22f5d3a7bb6079f52caf1235c02456afc1065` |
| `research/berger-tower-ray-20261226/ray_points.log` | `69a0b563de7a93c55e9e169bb3c0737a649a583b5bc959c643ea7c9a51a4374f` |
| `research/berger-tower-ray-20261226/ray_integral.log` | `89439bba0e575ed0c92487e7c0fbaa9ba247ce8de74bccbfc162936acbaea164` |
