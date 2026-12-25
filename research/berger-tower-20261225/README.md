# Receipts: climbing the Berger tower (25 December 2026)

These are the raw outputs behind [Climbing the Berger Tower](../../docs/research/climbing-the-berger-tower-2026-12-25.md).
Every log is the complete standard output of the script named in the table, run with `python3 -I` (numpy, scipy,
sympy, mpmath). The tower runs used one thread each (`OMP_NUM_THREADS=1` and its relatives). Random checks use fixed seeds.

| output | script | what it shows |
| --- | --- | --- |
| `checks.log` | `lowest_note_berger_tower.py checks` | conventions, brute force on the moving slice against eqs. (3) and (7), sector code against the dense formula |
| `sums_t<T>.log`, `tower_t<T>.json` | `lowest_note_berger_tower.py sums <T> <json>` | the regulated tower at seven proper-time cutoffs for stretch T (17 stretches) |
| `scan.log` | `lowest_note_berger_tower_scan.py tower_t*.json` | the extrapolated h1fin - h2fin at every stretch, the onset at t = 1 and the smoothness through t = 9/2 |
| `square_root_fock_pt4.log` | `lowest_note_square_root_fock_pt4.py` (t = 3, 1.5, 4.5, 7) | fourth-order Rayleigh-Schroedinger in Fock space against eq. (5.5) |
| `ruler_slow_unflowed.log` | `lowest_note_ruler_slow_unflowed.py` | the full unflowed calibration of the charge-four ruler, symbolically |
| `ruler_flowed_axial_variance.log` | `lowest_note_ruler_flowed_axial_variance.py` | the flowed axial variance erfc(u sqrt(8s))/(2u) against quadrature |
| `sourced_global_min.log` | `lowest_note_sourced_global_min.py` | multi-start minimization of the sourced potential |
| `sourced_minimum_set.log` | `lowest_note_sourced_minimum_set.py` | the completed-square identity of Proposition 4.1 |
| `sourced_normal_modes.log` | `lowest_note_sourced_normal_modes.py` | the six normal modes of Statement 23 against a direct Hessian |
| `free_competitors.log` | `lowest_note_free_competitors.py` | free two-quantum competitors at the exchange, neutral and charge two |
| `exchange_b5_table.log` | `lowest_note_exchange_b5_table.py` | the low-end table R_i, q_i*, T_i against the block operators |
| `exchange_b5_rational.log` | `lowest_note_exchange_b5_rational.py` | the rational reduction of the low-end sign test |

## SHA-256

| file | SHA-256 |
| --- | --- |
| `scripts/lowest_note_berger_tower.py` | `34b15be12b2bf2450e2fb909dbb81c543b900ddfb0508f89eca40575c03856b8` |
| `scripts/lowest_note_berger_tower_scan.py` | `b7da4c58d330ac4f2ae72c783af620eedfcf9d3965a809e63100083ae76fae89` |
| `scripts/lowest_note_square_root_fock_pt4.py` | `754d3acbf11c1d44f9189ac3d8513d55b6bdad7313e2ccf7df1c9d54f4db5e0b` |
| `scripts/lowest_note_ruler_slow_unflowed.py` | `31e92035526abdfc10f46b940d70d1c8251c1b1a7df98da7bd4dc8dbc0bd2d86` |
| `scripts/lowest_note_ruler_flowed_axial_variance.py` | `823fac06b1faa4ff1ea4198cb09abab3ab3c547dda5dbb3adf5b8526a1a4887e` |
| `scripts/lowest_note_sourced_global_min.py` | `789d6e21d4b4ab950d2645981b9b10e678cb607c2f16e678dfcc47fa4b3c78a1` |
| `scripts/lowest_note_sourced_minimum_set.py` | `a2e3e2e2ca242e8a2bf41828eaa8df40732b87605ca3d13bc1df583438c3f89c` |
| `scripts/lowest_note_sourced_normal_modes.py` | `9d4e47e80e936cb302b9318dd9d8ed8b978bc08a808a5fce86736963da490106` |
| `scripts/lowest_note_free_competitors.py` | `a873324dc11243256834397858ddccc949f450bf851cefe7d6f9d95098817450` |
| `scripts/lowest_note_exchange_b5_table.py` | `aecc9b9218fbe5863262796dda9699b522473fd99268aa3e766bbd97c4e3bf14` |
| `scripts/lowest_note_exchange_b5_rational.py` | `f02200582b9e7356191e61a7934d1a53aca7fb8b65ad490f584104409c169af3` |
| `research/berger-tower-20261225/checks.log` | `8971d7c5108f45a67a6f0d1c294ec43536f87fa69a99e750d857e1cef8e5a49f` |
| `research/berger-tower-20261225/exchange_b5_rational.log` | `ed93b11f6ef23f2ea71c695445638bd2168a1161be7ac52d3332edf641f0c41c` |
| `research/berger-tower-20261225/exchange_b5_table.log` | `1cb12974ca10dec3da1545030a99e010fd12cda0233942dcf77cef6d3c14e625` |
| `research/berger-tower-20261225/free_competitors.log` | `bf12e5319f4287ca30e85da6d79a54e0f6c78904c7b99fc5581832d07edd187e` |
| `research/berger-tower-20261225/ruler_flowed_axial_variance.log` | `bdfa47fd8b084ea3f443dc38c830dffbf3639cb66bd6bc284140c4487aa4475b` |
| `research/berger-tower-20261225/ruler_slow_unflowed.log` | `c63aa10940b825d14b0a3b536229ff3bc98900a7163d0971fc51f7dacdf9b7bb` |
| `research/berger-tower-20261225/scan.log` | `f0eaad3fa32c538ddb27a1c418b59df54d3d22c8d807a0799c5d8626880ff474` |
| `research/berger-tower-20261225/sourced_global_min.log` | `e0053d3fe091c7a6cef92c93b0c2681816022b18d7eba730fa99bb8976388558` |
| `research/berger-tower-20261225/sourced_minimum_set.log` | `66d88a79077e6de2ae985cf7b52d4422449ed46178e5baa656dc1db447430880` |
| `research/berger-tower-20261225/sourced_normal_modes.log` | `bd26e1adbde1044a5a8782ffced73bff65644fd47dcbca3b8f3bb1c7bec77c5b` |
| `research/berger-tower-20261225/square_root_fock_pt4.log` | `46573aa06bb53a6df236c2a308034a2dfa59ae258d5fda7ca47919f1c3e1470c` |
| `research/berger-tower-20261225/sums_t1.02.log` | `db06ec05de8eace5e347b0a71ded4df535bc316124274bd71800439d29ab9290` |
| `research/berger-tower-20261225/sums_t1.05.log` | `49297319199127f78d66d6f1a4aa5f9379f8a213a677d83d3f6c5d769ef1f881` |
| `research/berger-tower-20261225/sums_t1.1.log` | `90f88b50567900d1a4bdefd0650c9a22f66aed1f3e176443ee080cdd3898cd3b` |
| `research/berger-tower-20261225/sums_t1.2.log` | `1e23ce5079def4838b58123d5a6919d6b8306363e9d7b1336e8dfae3e939d85a` |
| `research/berger-tower-20261225/sums_t1.5.log` | `b4e4f52c1feb6442b531cf6eab12d2e2edcebc1867d6769cbb0c0c37fcb76cbf` |
| `research/berger-tower-20261225/sums_t1.log` | `da10008b061ade35f5e02f0b55777d279e2ba40005189f5833631eaa1865e9b7` |
| `research/berger-tower-20261225/sums_t10.log` | `71d53efc20a8058414eff894a8e9e4a289c671df08500bb99a14600fb3689af3` |
| `research/berger-tower-20261225/sums_t2.5.log` | `d036c2204b1f83ad1f8f02b2134d6cc0c9be6d42a632e577c43abd3fe5daf3ca` |
| `research/berger-tower-20261225/sums_t2.log` | `8a450bb50ed49b71b0b6e9ff7bfe5efc09db466dba18deceec317995c73734ec` |
| `research/berger-tower-20261225/sums_t3.log` | `dd758965839f5b529da7e545a1f3cdef60969db12dbe0fd62597d4895ee2e82d` |
| `research/berger-tower-20261225/sums_t4.25.log` | `313aaf3393987890383969167ac187f8509232dea76cf61456172154808bb963` |
| `research/berger-tower-20261225/sums_t4.4.log` | `1ced92001b423a53fcbf067cf32d92dc7bdb31c5a1e6220da2b22984cd695385` |
| `research/berger-tower-20261225/sums_t4.5.log` | `a1c99c8cad9d71156e369bd903d9b3267750a668fd8379a383702da5087bae92` |
| `research/berger-tower-20261225/sums_t4.6.log` | `28a9907231564f366b2744ad1e9a9a49b3d577822eea83918b3bf4fa38a8fc26` |
| `research/berger-tower-20261225/sums_t4.75.log` | `09faaafaf0a4f99198b0e2a3af1d0c42772bdee6c3bd84962700b05f0361a132` |
| `research/berger-tower-20261225/sums_t4.log` | `8350273c2292e5c057f756e5f1d71744eec4cbcfcada4e0053e2e3644f1e0223` |
| `research/berger-tower-20261225/sums_t6.log` | `f7e07edd90f5599286c7d8a79db914a192a1ea4438b35879b7844160b4e630ce` |
| `research/berger-tower-20261225/tower_t1.02.json` | `0b91f48031a3c579d401a8a186a4946f9b4c41f587e21c5cf3fe3ea66aab65c5` |
| `research/berger-tower-20261225/tower_t1.05.json` | `493d1d999ce3e03fcb46087331f1cf66a5566acc169ff031e6b55c2eb9228622` |
| `research/berger-tower-20261225/tower_t1.1.json` | `fae03c3dc6ad9c0d3ef21d0b2e561edd5a7cacb60111e7597e0629c287dc94b0` |
| `research/berger-tower-20261225/tower_t1.2.json` | `5ee3f4d3dc3133d0fc47ac9b1e694fd90408329ffa27802c591574edb4054845` |
| `research/berger-tower-20261225/tower_t1.5.json` | `6cd7d3725415bdd2dc70af01c99b01ec7300d029311055719f2e3eaaa109a88b` |
| `research/berger-tower-20261225/tower_t1.json` | `b107deeca49be14f8fb4aee1518f9dd24a8ae33870304a0ec84223fb0888e6ea` |
| `research/berger-tower-20261225/tower_t10.json` | `b13e92f2b77382ae133f630c8e742cd3e289bcd645f0193a83c713e575ca2591` |
| `research/berger-tower-20261225/tower_t2.5.json` | `47e72a52e71b764777638628590b893479642edb0d96c0d41948bb8bd14f36a6` |
| `research/berger-tower-20261225/tower_t2.json` | `62973397ce8738e5d64b3671becf3172444b02eba7812b687ab53112ab5ac51d` |
| `research/berger-tower-20261225/tower_t3.json` | `06cba4ac9ecdbc25d025724d2c5bdb810fd9c497f8286e08858f0c82b2fab4b6` |
| `research/berger-tower-20261225/tower_t4.25.json` | `a538277124ab5b0015e2283b25cf0af93476723923bd3cd0e12fe4943426630d` |
| `research/berger-tower-20261225/tower_t4.4.json` | `289f963f5816db39fbd7e8e04d68a785fc4dfd2ddda85b3e916a16e9c0ae0744` |
| `research/berger-tower-20261225/tower_t4.5.json` | `0c66ffbd899fb7226f36231feba1e8cffb1b22ff0341616136d7fdc111c66e3a` |
| `research/berger-tower-20261225/tower_t4.6.json` | `eea5b9e37723b77bf4d8bc8c07f3cb373bd0895d7e7b56c087f098be32d71a58` |
| `research/berger-tower-20261225/tower_t4.75.json` | `635444bb34a2080a59656f2187da010c7efe04724f47fce91a579e02a95f0777` |
| `research/berger-tower-20261225/tower_t4.json` | `d41a8eaf88e54adff989349b54d0659bc6635fce3e6a98e198e04532ebf30717` |
| `research/berger-tower-20261225/tower_t6.json` | `de076283360fd048bd29a72fe2ceb0f3d142294b6260192c2c032aeee28cf089` |
