# D.11 on small lattices: run logs (27 Dec 2026)

Logs of every run quoted in docs/research/the-signed-comparison-on-small-lattices-2026-12-27.md and
docs/research/the-shell-form-of-the-signed-comparison-2026-12-27.md.
Reproduce with python3 -I scripts/lowest_note_d11_lattice.py stage1|stage2|stage2b|explicit,
python3 -I scripts/lowest_note_d11_two_chord.py check|converge|run disk|run sphere|refine disk|refine sphere,
python3 -I scripts/lowest_note_d11_pert.py check|explicit, python3 -I scripts/lowest_note_d11_shells.py,
python3 -I scripts/lowest_note_d11_refine.py check|fit refine_grid.log,
python3 -I scripts/lowest_note_d11_pert2.py check|extra|grid N (refine_grid.log is grid 1..10), and
python3 -I scripts/lowest_note_d11_pert3.py check|cubefock|box N|fitbox refine_box.log (refine_box.log is box 1..4).

| file | sha256 |
|---|---|
| `check_two_chord.log` | `d4d47d769731e5e2ad142915237606227acc98737bdff108bc17591defa850f2` |
| `converge_two_chord.log` | `2ac2170f7076ecf514195377530331620e5cad4e6f9e0378627d9932c9ae779e` |
| `explicit_time_cells.log` | `739b1a84d0127164ded6d99ebbfdb4a04f436a7c27839323ce8b4539049c3629` |
| `pert_check.log` | `df457a2632a51deb044f725ec2759f6877c6b53fa1ccd47ef4028883d29b72ef` |
| `pert_explicit_time.log` | `223aa64c05cadaac2f914376d04c6c81c29bb875a610688d51b37932eda03230` |
| `pert2_check.log` | `4dccf72f751e6751d8786374f2654c020fff165deaec78f946c693f177a23c2e` |
| `pert2_extra.log` | `65e77c5c039df6f9957ef464b14db887dcb95d673d53bcc30a3c30c556f31a3d` |
| `pert3_check.log` | `9d2f0a443d444267b1afdc016316c74e7c7233625f195a0ac3a3f89bfa9dbfdf` |
| `pert3_cube_fock.log` | `1450aade04d11e75b99f32458343e087d806fd61b1c7f03c2e1b0ec6982b1461` |
| `refine_box_fit.log` | `acb5f9287a94b11c296b9800bbfda101521fe7caf197829c595ecbedd8246e3c` |
| `refine_box.log` | `b366880ab183031662b6680675a7ce0349986fdae1ca68707a641f74b90e73be` |
| `refine_disk.log` | `3f4621006a6db6b67632da49518650af0c3a394536f1aeabbf228b4cf40a4dc7` |
| `refine_fit.log` | `64477b6c7eafd3991b73bbb6dedf76ba109925f06693ef959357cfb24622d828` |
| `refine_grid.log` | `a924fd30ddc9987d6aa0bcd92e631ce3f9ea3d55c7c36c297a0e38cb5a20e581` |
| `refine_sphere.log` | `f801358757c7b00c0fbc42cfce2f4058f2795ba0fc07fc19ce8f9bcab4c59626` |
| `refine_trees_fock.log` | `db3571307fcf95afb01a58ae5a00823f0d1251ac252f05408e8e0352d7c8f6c4` |
| `run_disk.log` | `cedbd684441d7b1ca37423d10602d45538fd80bec1112cddce1352de04fd54e3` |
| `run_sphere.log` | `40e53447e8e6e73e514210c34c5236ae9fc8e62e7a1457489c6feeecd43734cb` |
| `shells_cell_family.log` | `d8076a537b2886b3a1fe34998eae07777f9bbabaa6f70aa5697ad1b40cc0ce1a` |
| `stage1_one_plaquette.log` | `79a8bb03b3fe0f9634f1d7d393ec9b90bdd18d953c96f282a9dd4f486e8f7ed5` |
| `stage2_separate_cells.log` | `d98252736d9ce8ea2410ff2955583312fd9c3aced4a6dbf8a322ec5d91e363a0` |
| `stage2b_drifting_width.log` | `d171f0ae2f6144fdb4e0dc88c66e596839b5f8bc64c137dbb2ea538ee3ece7cf` |
| `scripts/lowest_note_d11_lattice.py` | `adc7d4f556bab6bc7e9b3ab3bd9deda222a9465e68bb56926dbf574357cba344` |
| `scripts/lowest_note_d11_pert.py` | `c352b5e8fba175dd9ecccf936a069a2f3507bdf9eb297ddba8170b776e7701c7` |
| `scripts/lowest_note_d11_pert2.py` | `53e4c59ac104bdb2375c4cf1aaf7e62bd9d452008d8c4342494028c3e048b52a` |
| `scripts/lowest_note_d11_pert3.py` | `786c23b7c435a64a04374ff412ae52c6140e7bd64dc41caf8c7fccea24d20940` |
| `scripts/lowest_note_d11_refine.py` | `0f7c1032c8da19761223d1ebde30571a9bbe72a576896648fba1780f3983141b` |
| `scripts/lowest_note_d11_shells.py` | `8d18e690c7b48737c31bbb769e5fb3b6d179f66512c5b5ba503eb7b801c60646` |
| `scripts/lowest_note_d11_two_chord.py` | `a8e07871cbbf67a9d9ce910de4ae3dac6626849c30341e7527ec94025eca0ec7` |
