# Whole-Game Decompilation Checkpoint 198 — 2026-10-19

## Completed

Recovered `PlayerAttackComboBypassPath`, the attack-chain gate in `DoesAttackConnect__11CPlayerAnim` (DOL `0x80036B88–0x80036BD0`, 72 bytes). The readable C++ sets the bypass result only for previous/current attack types 0→1 or 1→2, and suppresses both when the prior animation's blocker bit `0x200` is set. Differential verification passed 65,792 pristine-DOL comparisons: exhaustive testing of all 65,536 previous/current byte pairs with the blocker clear and 256 blocker-set cases, including both combo pairs. It compares the original `r4` result, candidate return, and unchanged actor memory.

This is path-level evidence only; the 3,068-byte parent routine `DoesAttackConnect` remains assembly-backed as a whole. The preceding checkpoint's contact-sphere path at `0x80036D34–0x80036DB4` remains current and verified for 1,088 cases. Both path reports are separate, hash-bound modules and receive no function or byte coverage credit.

The 150-source relocatable original-source build succeeded; inventory refresh and 13-input reconciliation also succeeded. The output is not a matching DOL, and no boot/play validation was performed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 150
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to `BASELINE_MANIFEST.json`

- `research/player_attack_bypass_path.cpp`
- `research/player_attack_bypass_path.ld`
- `tools/verify_player_attack_combo_bypass_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-attack-combo-bypass-path-verification.json`
- `build/research/player_attack_bypass_path.elf` and object
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Evidence hashes

- `research/player_attack_bypass_path.cpp`: `03b0c9aba39abd35bfe256ec8f96fd6376e355167bb1412d4487677a8ba95fd9`
- `research/player_attack_bypass_path.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_player_attack_combo_bypass_path.py`: `8088cc9990dac2395f92626cd4a1c6227bbffe6a2fba51e387607a2a10ba4c76`
- `tools/build_original.py`: `97f0bd02b2db9b44842b5eb120239b4dcc9491e4b0095da6629fd9abe3ae908c`
- `tools/build_full_game_inventory.py`: `84c5b55e44c0cdecad6fcc4255029e70779dd86c561a10ab0ec44b13d1771fa2`
- `build/research/player-attack-combo-bypass-path-verification.json`: `b51c559c89817dddb98b7e6a1c0d54abad283aeb42173ff81bb1cddf8f237441`
- Candidate ELF: `ee37e62003415144ec1413e12459bb228bbb5255e7ae254ef2e514f45bca0c43`
- `build/original-build/original_recovered_all.o`: `7025611359ace6ebe7123926361048690ba1d01d0b462ec549043d4fe0b2fd78`
- `build/original-build/original_build_manifest.json`: `4656d7bca41008098ee7720e6d6da0141db4095364668fab299f49e3a3a63e50`
- `research/FULL_GAME_PROGRESS.json`: `f2cd50faa109ea8e51165c50e010c6fc00652c8e89f55ad26b9b5d47a2416c58`
- `research/FULL_GAME_PROGRESS.md`: `66c8220af482f95002db02e0e09e6628ca9cd621a1ab279ee919e8ca8b4bc4e5`
- `research/MERGED_DECOMP_PROGRESS.md`: `93b274292f24dcadeea572672fccf40ec340761c07b3b781d1e1577c825eb175`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue recovering the remaining branches of `DoesAttackConnect`, including attack-center selection, invulnerability/reaction/damage flow, and their original dependencies. Compose and test broader caller scenarios before any whole-routine credit. Then continue high-impact recoveries across the other unresolved gameplay, engine, environment, frontend, audio and runtime systems. Keep the full-game matching/build-layout axis active; whole-game decompilation remains in progress.
