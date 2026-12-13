# Whole-Game Decompilation Checkpoint 201 — 2026-10-19

## Completed

Recovered the non-belly attack-center dispatch in `DoesAttackConnect__11CPlayerAnim` from `0x80036C90` through the shared contact gate at `0x80036DB4`. The candidate calls the original `IsCarriedObjWeapon` at `0x800457A4`. For weapon subtypes, it selects the carried environment object's `position` at `environment + 0x22AC + carriedType*0x1BB0 + 0x1B6C` and loads the original weapon attack radius from `0x800F3EDC`; otherwise it selects the animation attack socket and normal punch radius. Both branches continue through the original `MATHS_VectorMagnitude` helper and the candidate contact gate.

The path passed 14,274 pristine-DOL comparisons: all 256 carried subtype bytes for each of 50 in-range object IDs, 1,024 additional randomized weapon geometries, and 450 threshold neighbors across the object slots. Fixtures verify the real DOL helper and original environment-object layout; the verifier compares the original contact flag and relevant player, attack, target, and selected object memory. Both helper dependencies execute unchanged from the DOL.

This remains path-level evidence; `DoesAttackConnect` is assembly-backed in the whole-function inventory. Belly selection is covered by the prior path report. Target invulnerability, reaction/damage handling, and full caller-level composition are still open. The 154-source original-source relocatable build succeeded; inventory refresh and 13-input reconciliation succeeded. No matching-DOL or boot/play validation was performed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 154
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to `BASELINE_MANIFEST.json`

- `research/player_attack_carry_dispatch_path.cpp` and `.ld`
- `tools/verify_player_attack_carry_dispatch_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-attack-carry-dispatch-path-verification.json`
- `build/research/player_attack_carry_dispatch_path.elf` and object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Evidence hashes

- `research/player_attack_carry_dispatch_path.cpp`: `5dbabc02ad49ebc92a7d23a878967318a69e0462aa9453ac0dad6c72d6297a8f`
- `research/player_attack_carry_dispatch_path.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `research/player_attack_socket_path.cpp`: `dd20347df0fabb357e567cd15b06ee3e807b7f50a2848353169203def6b97e1e`
- `research/player_attack_contact_path.cpp`: `ce440d1acd4b49f2ea5f59653213cc28ea214280ad0d669b30b8579937ab6766`
- `tools/verify_player_attack_carry_dispatch_path.py`: `0049af32ef53a2f37f7e9a39308a6b452cea7112903d567f5e85e20bb3efdd13`
- `tools/build_original.py`: `41cf1eb62958eb8c839d2fa4a3e234f64b0a6a6c9a2b9dead8ea454ff9ee6887`
- `tools/build_full_game_inventory.py`: `df80c19e2700c2a4a95b0cc3890c5105a6b34ef9f3418e1e5c3909da1a03bf4d`
- `build/research/player-attack-carry-dispatch-path-verification.json`: `ed3d24a82bbda69cf1b18adb438821c489c1572e1643513ecf78cdd65ac3630b`
- Candidate ELF: `d3fbdaf169a332a993e6c6ded0087d7a4c4f01d232b50056c86cf71080b62c38`
- `build/original-build/original_recovered_all.o`: `8615ed855de8b294044ce123cc941d1272e38489ef1e848534e3abbdafb12794`
- `build/original-build/original_build_manifest.json`: `4086f55e1c848484cc316712f707fe0a4fd20e7807631703e29427c02e58f92f`
- `research/FULL_GAME_PROGRESS.json`: `2b41269a76248b24245fb79de970a5c5358266a6d0a0a22162c8e6922c348979`
- `research/FULL_GAME_PROGRESS.md`: `a7b149ad61e002ead6dcb5812f5f90dc9d6c051b172ca217680bcd238d2833b8`
- `research/MERGED_DECOMP_PROGRESS.md`: `43aa317b1d9213b32a4a996d4caa12f824776c5a3160da488e15cb5a926b1f41`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue through the rest of `DoesAttackConnect`: recover its pre-contact eligibility and invulnerability handling, successful-contact reaction/damage/event side effects, and remaining returns. Compose the belly and non-belly dispatch paths into complete DOL-driven scenarios only after those branches and their state effects are represented. Then continue other high-impact game systems and the matching-build track. The whole-game assignment remains in progress.
