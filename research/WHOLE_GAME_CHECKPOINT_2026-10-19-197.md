# Whole-Game Decompilation Checkpoint 197 — 2026-10-19

## Completed

Recovered `PlayerAttackContactSpherePath`, the sphere-contact phase of `DoesAttackConnect__11CPlayerAnim` (DOL `0x80036D34–0x80036DB4`, 128 bytes). The candidate reads the selected attack sphere and target body sphere, computes the full 3D distance using the original `MATHS_VectorMagnitude` implementation at `0x800037C0`, and reproduces the original contact flag. 1,088 pristine-DOL comparisons pass: per-axis inside/on/outside radius cases, randomized finite actor positions and radii, and IEEE-754 edge encodings. The verifier compares the contact flag and immutable actor/reference records. The shared dependency executes unchanged from the DOL.

This is verified path-level recovery only. `DoesAttackConnect` remains assembly-backed as a whole; the remaining selection, invulnerability, reaction, damage and contact side-effect branches are not claimed recovered. The new candidate is in a dedicated source/ELF module and integrated into the original-source relocatable bundle. Existing `player_combat_paths.elf`-bound reports were restored to the unchanged source, and inventory marks the previously verified combat path evidence current.

The original-source build, inventory refresh and 13-input reconciliation succeeded. Whole DOL matching and boot/play validation remain unperformed; the source bundle is not a matching executable.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 149
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to `BASELINE_MANIFEST.json`

- `research/player_attack_contact_path.cpp`
- `research/player_attack_contact_path.ld`
- `tools/verify_player_attack_contact_sphere_path.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-attack-contact-sphere-path-verification.json`
- `build/research/player_attack_contact_path.elf` and object
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Evidence hashes

- `research/player_attack_contact_path.cpp`: `ce440d1acd4b49f2ea5f59653213cc28ea214280ad0d669b30b8579937ab6766`
- `research/player_attack_contact_path.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_player_attack_contact_sphere_path.py`: `8dc93927b9fc2deda474c558dd9daaba5b915f931239463c7627f4fc1fe24705`
- `tools/build_original.py`: `50f1e2167417f2fdc6f23690b5aea0b62c761e973cd7eb28237db6633d135739`
- `tools/build_full_game_inventory.py`: `a245b3a6166cec5a8f4ce75cac20f351faee51c3f7e9173dbc3d8ff104f0edf7`
- `build/research/player-attack-contact-sphere-path-verification.json`: `94cf48d31be775fab2c83417acf610d71b4ba0cd1cff853d67d60dea37c0eb66`
- Candidate ELF: `23188b15d51e76fccfc6f4fe1f162e960073d9faed5a4ecd8387daf90ca9ce59`
- `build/original-build/original_recovered_all.o`: `de73e29e839007e70a8900eead8b26a8450823710bdd7dd071620d7f1e1d7644`
- `build/original-build/original_build_manifest.json`: `d8e2f65aa805d27fc099a730c9511932157634bfb010ae4fe83762ca4818b3c1`
- `research/FULL_GAME_PROGRESS.json`: `79d58d7b128754e9edd78ce310885dc55584040d438e942ffa6adfc7735da1a9`
- `research/FULL_GAME_PROGRESS.md`: `4c4bd7a2b2004c1b0c136ad5f942377b262db4a8513862182464103a99730505`
- `research/MERGED_DECOMP_PROGRESS.md`: `b0af04efe79f8404bc30b0d4832a6cc781f53941c14c0fc542367cf02b3a7720`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue through the unresolved combat routine branches toward full `DoesAttackConnect` recovery, including its preceding attack-center selection and following reaction/damage paths; use callers and original data fixtures to broaden coverage. Then choose additional high-impact unverified gameplay/engine routines from the inventory rather than concentrating on wrappers. Preserve the independent matching-build track and document the external compiler/layout gaps. Whole-game assignment remains in progress.
