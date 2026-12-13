# Whole-Game Decompilation Checkpoint 202 — 2026-10-19

## Completed

Recovered the post-sphere contact/invulnerability decision in `DoesAttackConnect` as `PlayerAttackContactOrInvulnerabilityGate`. The original branch at `0x80036DD8` routes a contact miss to the consumed-attempt path when `r30` indicates target invulnerability; otherwise contact proceeds into hit processing. The source models this branch decision as contact OR invulnerability. Exhaustive differential verification passed 512 pristine-DOL cases (all 256 contact-byte values against both invulnerability states), comparing the original control-flow destination and candidate result. This is path-level evidence only; it does not recover the subsequent reaction/damage side effects or promote the full 3,068-byte parent routine.

Integrated the candidate into the original-source relocatable build. The build succeeded, inventory refreshed, and reconciliation checked 13 inputs. No matching-DOL or boot/play validation was performed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,412 (276,172 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 255,756 / 771,668 bytes (33.1433%)
- Assembly fallback: 614 routines / 483,948 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 155
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Evidence hashes

- `research/player_attack_contact_invulnerability_gate.cpp`: `adcb6949c1a2f8601fabbdf365015d50681668035986168ac3e4bc3ad8cca719`
- `research/player_attack_contact_invulnerability_gate.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_player_attack_contact_invulnerability_gate.py`: `6d77ac44fff0c543ea027c36f088fbbd577aec5d1826b242bfe170209ad2087a`
- `tools/build_original.py`: `9004c2a24e7d1b0b28df98f11a55f8f038282782c259fcf0e6f56678b1b75607`
- `tools/build_full_game_inventory.py`: `128462406ea5130691321b6beb709ac62d2983cda87bd7f53ab39f74604fd08a`
- `build/research/player-attack-contact-invulnerability-gate-verification.json`: `578ae2cfc9079889adc6a0710d911fd72e70a50b60285c2aa7f5cff7e5305109`
- `build/research/player_attack_contact_invulnerability_gate.elf`: `13e2a167843ab7832ecc7e82c01693aeca7a90b7c9340e5e16ff5ba3cbc6f0d4`
- `build/original-build/original_build_manifest.json`: `7e95592cb81619a6f18811dbbed7e3a7e4550a87a68861d3a03d514ab626279e`
- `research/FULL_GAME_PROGRESS.json`: `492aa293e24f6415515200a8dcbadcc204c0682bfbff1024883e30ccff9fe599`
- `research/FULL_GAME_PROGRESS.md`: `340544baf9ef6bb77a837cfcba7120e0fbadf99d1fab16b21113775bdd8e7b56`
- `research/MERGED_DECOMP_PROGRESS.md`: `507b76984dafd90732e7bb2430a314422498e31a148ab97300b1dfcdd6aeca99`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue through `DoesAttackConnect` reaction, damage, event/audio effects, and return paths, then compose the attack-center/contact and invulnerability branches with whole-routine DOL scenarios. Keep other high-impact gameplay and engine systems in scope, and continue the independent matching-build/layout track. Whole-game decompilation remains in progress.
