# Whole-game decompilation checkpoint 174 - 2026-10-19

## Recovery increment

Continued the timer-zero state-5 bomb branch after its initial effect dispatch. Added a readable candidate for the empty-player-list continuation at 0x80032690: dispatch the object-ID-derived effect sound, request the state-8 transition through 0x80030E64, and take the original zero-player-count bypass. Pristine-DOL differential execution passes 84 cases spanning selected object IDs and all representative table indices plus randomized IDs/indices. It compares service order, integer arguments, and the floating sound parameter. Both services are intercepted; nonempty player rosters and later object/player effects are excluded.

This fragment is integrated into the original-source relocatable build and progress inventory. Build, inventory generation, and 13-input reconciliation pass. It remains partial-path evidence and does not change complete routine or byte coverage: 1,396/2,381 routines; 275,080/771,668 game-specific bytes (33.0018%); 630 assembly fallbacks/485,040 bytes; 355 SDK/runtime routines/172,972 bytes. No boot/play validation was run; the object is not a matching DOL. Overall whole-game work remains in progress.

Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state5_bomb_zero_no_players.cpp` - `4e61a49bc02218cf521e8b912ea2c19c47afa167f9d889d611e8ad654d59d391`
- `research/environment_state5_bomb_zero_no_players.ld` - `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state5_bomb_zero_no_players.py` - `9457bf2c440e84f380fc2bbcef80a5d437934e81f68745d2f9bf0e65fcffa985`
- `research/environment_state5_bomb_zero_effect.cpp` - `5729aaec12acf0bb9a5729d4ed6b0922651ef8b974db96b4cb1fe36112f4b3a7`
- `tools/verify_environment_state5_bomb_zero_effect.py` - `366442ef921649c8317a084c1abfc450db017be74ab2372f5d47a8822d9c9817`
- `tools/build_original.py` - `3fbd64619a209015ece5ef707b58ad8f91f1244fa0001f623542177b0d710904`
- `tools/build_full_game_inventory.py` - `d412c2a58c634c1def63e95ab02ed6d36b9c655e7408abf966c0c2e2a7265fec`
- `build/research/environment-state5-bomb-zero-no-players-verification.json` - `d6e4362ad2006ce079b9886fcfc2e277722c9e33f9c00dda01cc2327c95e50fb`
- `build/research/environment-state5-bomb-zero-effect-verification.json` - `0376948125bff61c865bf812e9f8174520079044c6695923a6c59167dc63e450`
- `build/original-build/original_recovered_all.o` - `0a48d65e5a9a670d92f4c946810bf442e903aa5009f6e0df1653db0dcca62b82`
- `build/original-build/original_build_manifest.json` - `9240adad80a0deeb6e459a91f7dba658439e9482849bbe889944a5eee0441341`
- `research/FULL_GAME_PROGRESS.json` - `5c26222afb8f53fc2ee85f67c9574740e1014d739f894879e84143351f6ea7d3`
- `research/MERGED_DECOMP_PROGRESS.md` - `1b13b98f5738ea1d960433cce8c489b8fa9ca0e90f2c6811404b30ba88db326b`
- `baserom.dol` - `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` - `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state5_bomb_zero_no_players.cpp`, `.ld`
- `tools/verify_environment_state5_bomb_zero_no_players.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state5-bomb-zero-no-players-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the state-5 zero-timer branch with nonempty player rosters and arena-specific player/effect handling. Recover the per-player loop with its complete original game/player fixtures and intercepted service effects, then proceed to state-6 collision/physics and other game systems. Keep each narrow path distinct from full routine recovery and pursue matching-DOL work independently.

Whole-game decompilation remains active and incomplete.
