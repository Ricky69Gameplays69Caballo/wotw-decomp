# Whole-game decompilation checkpoint 173 — 2026-10-19

## Recovery increment

Recovered the first timer-zero state-5 bomb effect dispatch in `func_80031FBC`, from 0x80032610 through the initial effect-manager call at 0x8004DFCC. Readable C selects the special effect argument when the game context byte is 7 and the bomb owner's subtype byte is 6. Pristine-DOL differential verification passes 62 combinations, including both predicate edges and random byte values, comparing all seven integer arguments and f1 scale at the original call boundary. The effect service is intercepted; downstream effect creation and the remainder of the bomb branch are not claimed.

The candidate is included in the original-source relocatable build and the full-game path inventory. Build succeeds; inventory generation and 13-input progress reconciliation pass. Because this is a partial path, overall verified-function/byte coverage is unchanged: 1,396/2,381 routines; 275,080/771,668 game-specific bytes (33.0018%); 630 assembly fallbacks/485,040 bytes; 355 SDK/runtime routines/172,972 bytes. This candidate does not add a complete-function credit. No boot/play validation was run and the relocatable object is not a matching DOL. Overall assignment remains in progress.

Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence hashes (SHA-256)

- `research/environment_state5_bomb_zero_effect.cpp` — `5729aaec12acf0bb9a5729d4ed6b0922651ef8b974db96b4cb1fe36112f4b3a7`
- `research/environment_state5_bomb_zero_effect.ld` — `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- `tools/verify_environment_state5_bomb_zero_effect.py` — `366442ef921649c8317a084c1abfc450db017be74ab2372f5d47a8822d9c9817`
- `tools/build_original.py` — `1702d508ca2f7b96967a0e12d2e363eacd92d988baf36b0e959e9ec1b62edea0`
- `tools/build_full_game_inventory.py` — `ca36f53dd5d3db24f3f65cb3dc43840cf7e22597d1158f6a6e662516c179e59f`
- `build/research/environment-state5-bomb-zero-effect-verification.json` — `0376948125bff61c865bf812e9f8174520079044c6695923a6c59167dc63e450`
- `build/original-build/original_recovered_all.o` — `075262472a23bf1826a4dc70f8da9d116f9f2feac9c38361bb43302fd2512694`
- `build/original-build/original_build_manifest.json` — `18107b005eeb3052f98f576f8cd0aa485dbd5ecf7a96605607e5f10b30a3c73f`
- `research/FULL_GAME_PROGRESS.json` — `c900dd429bf7f53b7a86cae06aeab09ad81a4073888f465fb572a93526a2c093`
- `research/MERGED_DECOMP_PROGRESS.md` — `5432972961fb240714ed4d31c54e17eee6e563fad2347fcf80bbd3e28bd7ea72`
- `baserom.dol` — `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json` — `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed paths relative to preserved baseline

- `research/environment_state5_bomb_zero_effect.cpp`, `.ld`
- `tools/verify_environment_state5_bomb_zero_effect.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`
- `build/research/environment-state5-bomb-zero-effect-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next work

Continue the state-5 timer-zero branch after the initial effect call: determine and verify the arena-specific effect/resource path, then the owner/player scan, audio selection, and state transition. Treat each call boundary as a partial path until the full branch can be tested with complete game fixtures. Continue other engine/player/battle/frontend/audio/build-layout targets alongside this environment work; do not treat the unchanged coverage percentage as whole-game completion.

Whole-game decompilation remains active and incomplete.
