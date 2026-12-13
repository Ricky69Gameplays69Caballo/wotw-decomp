# Whole-game decompilation checkpoint — 2026-10-18 CPlayerAnim environment/effect path

## Contiguous input-filter paths

Recovered readable C++ for the environment/effect dispatch window of `FilterInvalidInputs__11CPlayerAnimUl`, DOL `0x8003831C` through `0x800383BC` (160 bytes), in `research/player_input_candidates.cpp`. The candidate invokes the original `ObjectInRange__12CEnvironmentP5Vec3Ff` and `CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv` dependencies. The verifier intercepts both dependencies identically, logs their arguments and order, and controls the proximity result; their bodies are outside this slice's claim.

`tools/verify_player_input_environment_effect_path.py` passes 60 DOL comparisons covering the no-object sentinel, valid indices, result-byte truncation, object-type eligibility, excluded character 9, player-index forwarding, owner proximity output, and effect dispatch. It compares the full animation object, the owner output neighborhood, input words and dependency logs. After this source edit, the two previous path verifiers were rerun and still pass: 4,096 cases for `0x80038258`–`0x8003831C`, and 4,096 for `0x800383BC`–`0x800385B0`.

These three contiguous slices cover `0x80038258`–`0x800385B0` (856 bytes) of the 2,996-byte parent function after its prologue. They are recorded as verified path-level recovery only and receive no full-function or byte-coverage credit. Remaining filters and the parent routine's prologue/epilogue are still assembly.

## Build and inventory

The original-source relocatable build succeeds with 111 source modules and a current manifest; it is not a matching DOL. Inventory and reconciliation succeed. Whole-function counts remain 2,379 routines; 1,350 verified / 264,244 total code bytes, including 243,828 game-specific bytes (31.60% of the 771,668-byte game-specific denominator); two unverified whole-function candidates / 1,860 bytes; 672 assembly fallbacks / 494,016 bytes; and 355 SDK/runtime routines / 172,972 bytes. The three new path slices are reported separately with no function or byte credit.

The DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`. Tool versions: Zig 0.15.2 and AMD LLD 23.0.0.

## Evidence hashes

- DOL SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Shared C++ candidate source SHA-256: `5a138d29ecdebfeb8974c5a6c48844bf0abb45d8e0831e6fadacba20ab097c6c`
- Linker script SHA-256: `052253d1c637c14a826e439556fe1f1440bf48b8cd5f73318c18fa0aa7e43f50`
- Prefix verifier SHA-256: `d827edc3711271361d0710c568345d544c84b0e1e5e6c666c6a5bac25500ec12`
- Mode/timer verifier SHA-256: `65d3122cec623c2da3c878368251996fa34ede34aa83b233aa6a34f6fc716bb2`
- Environment/effect verifier SHA-256: `0b5d659712a00951ea46e304650f427afd4c010ac430e6d8f27300c261136b69`
- Prefix report SHA-256: `1ede3e3ff39b86184d68859b3ec73f7cc52bd87a5ea7e120aa32134edf5aa265`
- Mode/timer report SHA-256: `a1926288fd97ed9e6c2bbed18a53921e142f86a443e0f27251f5b9b7f6b1092c`
- Environment/effect report SHA-256: `a61970efdab5adb47b8a7db1c8d4a3c1f002516bfdfb5d133c8e8576599283ef`
- Candidate ELF SHA-256: `d9ee73e9a2dbbaf3c64aee29a0f474481c869688bcb22ad7b084f675131721b6`
- Integrated source bundle SHA-256: `2fcee096ecb122a6deb39bbab9d97e3049ef717abe0993a89a6cdd02a83d85b2`
- Build manifest SHA-256: `80054edf589c9b477daf873be7814385701b369e2a09366a3b4adce0c4b0b497`
- Full progress JSON SHA-256: `7588da16bfc72230f0f999a5cf25480358f0872ebe273d5980fd857ad556b589`
- Reconciled progress JSON SHA-256: `aab1f7a13cf788ce180a31aeb077092ffac3e27930abb84c48c9c38d0cca8cef`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed files in this increment

`research/player_input_candidates.cpp`, `tools/verify_player_input_environment_effect_path.py`, `tools/build_full_game_inventory.py`, the three `build/research/player-input-*-verification.json` reports, `build/research/player_input_candidates.o`, `build/research/player_input_candidates.elf`, `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No original assets were modified. The repository has no Git metadata; the baseline manifest remains unchanged.

## Next work

Continue `FilterInvalidInputs` from `0x800385B0` through the remaining mode, animation, and cooldown branches, then complete the 2,996-byte routine with a function-level differential harness. After that, continue player movement/combat and battle lifecycle recovery across the whole executable. Preserve the separate work on Beach state/render candidates, frontend/audio/runtime, and original DOL data/build matching. Full-game recovery remains unfinished.
