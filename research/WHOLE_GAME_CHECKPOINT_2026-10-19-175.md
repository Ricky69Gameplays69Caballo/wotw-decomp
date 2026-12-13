# Whole-game decompilation checkpoint 175 - 2026-10-19

## Recovery increment

Extended the state-5 timer-zero bomb path through the player roster loop at 0x80032690. The candidate dispatches the object-ID-derived sound, requests the state-8 transition, skips the matching owner slot, checks each player record at `+0xB388`, and calls the per-player effect service with the original effect pointer and scale/depth constants when eligible. Pristine-DOL differential testing passes 136 cases across roster counts 0-4, owner IDs, active/inactive records and randomized indexes. It compares the service sequence and exact integer/floating arguments. The sound, state-transition and effect services are intercepted; their internals, rosters above four, and subsequent independent bomb effects are outside this path claim.

Integrated the candidate into the original-source relocatable build and inventory. Original build, inventory generation, and reconciliation across 13 inputs pass. This remains path-level evidence, so full routine/byte coverage stays at 1,396/2,381 routines and 275,080/771,668 game-specific bytes (33.0018%); 630 assembly fallbacks/485,040 bytes and 355 SDK/runtime routines/172,972 bytes. No boot/play validation was performed; output is not a matching DOL. The whole-game assignment remains active and incomplete.

DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state5_bomb_zero_roster_scan.cpp` - `aa6cede4a952e3b06e08b63cc21e39b2d3c665cec115d4be5a47a0a9530d72b0`
- `research/environment_state5_bomb_zero_roster_scan.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state5_bomb_zero_roster_scan.py` - `926cdc5920452f3f4e9e4bae847296a7b7ddd4aca598ddaec23a496e1de1b2bd`
- `tools/build_original.py` - `3e8582c0752933afb446fff547c16f52dbb721af5ad98a1b9f998a2ce4858129`
- `tools/build_full_game_inventory.py` - `b505e077d269b1ed6479b21454eb8830fe734adc2a7528e0c5f479e0958af063`
- `build/research/environment-state5-bomb-zero-roster-scan-verification.json` - `b77ce943cee65af27c3a687af10911191061555aae0bd1722fa5a1abe2cf72e3`
- `build/original-build/original_recovered_all.o` - `6e37576e91d44c353ae896d770d504b9bd140c64bc5477f88497c1ceadd85d89`
- `build/original-build/original_build_manifest.json` - `4111903ccf094f37c686439a186f3a5e047ccd159fe937f1b5632274b6981c5b`
- `research/FULL_GAME_PROGRESS.json` - `051fa260853e9772fe33dc95d799633c315ba5b901f11fa1b288a03b4636410b`
- `research/MERGED_DECOMP_PROGRESS.md` - `c8e38bf0c21fcf56efdd27e4644ccda6c492e7ece4d2bbfca0c21b9e40df13b9`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state5_bomb_zero_roster_scan.cpp`, `.ld`
- `tools/verify_environment_state5_bomb_zero_roster_scan.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state5-bomb-zero-roster-scan-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue after the per-player loop into the later object-target effect iteration at 0x800326FC, including its object availability test and 0x8003BEC4 call arguments. Then keep advancing the full timer-zero/arena-special path and the other whole-game systems. These fragments are not complete `func_80031FBC` recovery and do not substitute for whole-game behavior or matching-build evidence.

Whole-game decompilation remains active and incomplete.
