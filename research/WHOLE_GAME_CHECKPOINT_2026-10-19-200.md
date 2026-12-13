# Whole-Game Decompilation Checkpoint 200 — 2026-10-19

## Completed

Recovered and composed the belly-attack center/radius branch in `DoesAttackConnect__11CPlayerAnim` with the shared sphere-contact gate. The path starts at `0x80036C58`: it copies the attacker body center through `animation+0x89C`, then sets attack radius to the body radius at `owner+0xAFD0` plus the original 3-unit constant at `0x800F3ED8`. It continues through the shared three-dimensional target-sphere test and ends at `0x80036DB4`.

The compiled C++ path passed 2,148 pristine-DOL comparisons: 2,048 randomized finite fixtures using Tom/Jerry body radii, 36 threshold-neighbor cases on all axes, and 64 IEEE-754 probes. It compares the original contact flag and complete attacker, owner, target-reference, and target memory. The vector-magnitude dependency executes unchanged from the original DOL.

The path is integrated in the original-source relocatable bundle and inventory, without whole-function or byte credit. `DoesAttackConnect` remains assembly-backed as a whole; carried-weapon setup, full invulnerability/reaction/damage branches and broader caller scenarios remain unverified. Original-source build, inventory refresh, and 13-input reconciliation succeeded. No matching DOL or boot/play validation was performed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 153
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to `BASELINE_MANIFEST.json`

- `research/player_attack_belly_path.cpp` and `.ld`
- `tools/verify_player_attack_belly_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-attack-belly-contact-path-verification.json`
- `build/research/player_attack_belly_path.elf` and object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Evidence hashes

- `research/player_attack_belly_path.cpp`: `ef74120a1088dca47c570cd77b4ecc99e6089f360759b766aff2e57c1489aa38`
- `research/player_attack_belly_path.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `research/player_attack_contact_path.cpp`: `ce440d1acd4b49f2ea5f59653213cc28ea214280ad0d669b30b8579937ab6766`
- `tools/verify_player_attack_belly_path.py`: `61b97878a1644dd52d91999d2920cb2168f4b5677c5e51339f12119d3f657f35`
- `tools/build_original.py`: `a516bf6625fe613c1a6bafa7b5370d3a87bb9abf40688e8de9e5b9dd61e309da`
- `tools/build_full_game_inventory.py`: `1769775692331702db76e20fea9cc6c888675797273b994dee6d7e39894df944`
- `build/research/player-attack-belly-contact-path-verification.json`: `f1cef82f5142b79ca0f619d02224549f78a917bfa85a23efa85fac5f3f3becb4`
- Candidate ELF: `681ddd32ae255eabefce650d389c1fba8cc189e5d9e7d39693a168792cea710b`
- `build/original-build/original_recovered_all.o`: `a3db1f8cf23c4ff3197222dd972c814ce3e8fb2687be729443f58742af5ab8b8`
- `build/original-build/original_build_manifest.json`: `f9165202b846c93b555f5cd71fdd62a20a92994ef93955114722d0bb927f0000`
- `research/FULL_GAME_PROGRESS.json`: `71bed0d13415f4647b70fb9681fea8033d71ce6d08741ec8b48df7bf354fb500`
- `research/FULL_GAME_PROGRESS.md`: `1646216573a20676d37134ed61a9a8c4ea7d46ab2631aed9ccb7c1a51da59cbf`
- `research/MERGED_DECOMP_PROGRESS.md`: `f1c950ff34ecf94c27b3cfe20a04f3420bfde75726d4eb6312e864ca8b3b9a16`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Recover the carried-weapon setup branch (`0x80036C90–0x80036CFC`) with real environment-object/carry fixtures and its weapon-position table, then compose it through the shared contact gate. Continue with target invulnerability, reaction selection, damage, and complete original callers. The whole-game assignment remains in progress.
