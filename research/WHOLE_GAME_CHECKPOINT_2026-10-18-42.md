# Whole-game decompilation checkpoint — 2026-10-18 player input prefix

## CPlayerAnim input path

Added readable C++ for the initial `FilterInvalidInputs__11CPlayerAnimUl` segment as `FilterInvalidInputsStateMaskPath` in `research/player_input_candidates.cpp`. It translates the special animation-state mask and the first two action-edge checks, including their owner-flag side effect. The DOL window is `0x80038258` through `0x8003831C` (196 bytes). The parent function's remaining logic stays in the original assembly; this path slice receives no function or byte coverage credit.

`tools/verify_player_input_path.py` passed 4,096 pristine-DOL comparisons across all 256 state-byte values, nine targeted masks, and seven deterministic random 64-bit inputs. The report compares returned high/low words and the modified owner flag and is bound to the DOL, C++ source, linker script, verifier, object and ELF. `research/player_input_candidates.cpp` is included in the original-source candidate build.

The first comparison runs exposed two translation errors that were corrected before the passing run: the shift/mask test reads edge bits from the low input word, and an accepted edge also sets bit 20 of that word. The assembly has no corresponding writes to other memory in this window.

## Build and inventory

The 111-module original-source relocatable build succeeds; its current manifest reports `manifest_current: true` and `matching_dol: false`. Inventory and reconciliation both succeed. Inventory remains 2,379 routines: 1,350 verified / 264,244 total code bytes, including 243,828 game-specific bytes (31.60% of the 771,668-byte game-specific denominator); two unverified whole-function candidates / 1,860 bytes; 672 assembly fallbacks / 494,016 bytes; 355 SDK/runtime routines / 172,972 bytes. The new input path is recorded as a verified path segment, excluded from function and byte totals. The 980-byte Beach renderer candidate also remains unverified as a whole routine.

The DOL SHA-1 is still `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` SHA-256 is still `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`. Configured compiler versions: Zig 0.15.2 and AMD LLD 23.0.0.

## Evidence hashes

- DOL SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- C++ candidate SHA-256: `8cef1fb2961078baef2c51f34ed88ef1b8e5727b5c21a8b1e8341e2cf795ad19`
- Linker script SHA-256: `052253d1c637c14a826e439556fe1f1440bf48b8cd5f73318c18fa0aa7e43f50`
- Verifier SHA-256: `d827edc3711271361d0710c568345d544c84b0e1e5e6c666c6a5bac25500ec12`
- Verification report SHA-256: `ea8b360efff9bfc9bc5df9d625a57536a906ef776ae9fe314671cfd94f8bc647`
- Candidate ELF SHA-256: `4a349d4688daf4341d1ef5d41c99190e7e5bf8aea09e81329c74bb3db54a7bfb`
- Candidate object SHA-256: `07d520b25deea18019a9f56e9b625125c6886f1ad649f2efe2c77a1303867870`
- Integrated source bundle SHA-256: `e9f2230a3c80daaa73ad29d962016c7e41c0369a59ee27414ea21318b68cd6e2`
- Build manifest SHA-256: `bb1b763e93b7dd1fcbb5ae1398e50a80de50827777af0421c61f9aa33c4a13840`
- Full progress JSON SHA-256: `406e3e754e448212df707a926b989cef47274c89f10279884fed8d0c428c9241`
- Reconciled progress JSON SHA-256: `aab1f7a13cf788ce180a31aeb077092ffac3e27930abb84c48c9c38d0cca8cef`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed files in this increment

`research/player_input_candidates.cpp`, `research/player_input_candidates.ld`, `tools/verify_player_input_path.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, `build/research/player-input-path-verification.json`, `build/research/player_input_candidates.o`, `build/research/player_input_candidates.elf`, `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No original assets were modified. The repository has no Git metadata; the baseline manifest remains unchanged.

## Next work

Continue `FilterInvalidInputs` from the verified join at `0x8003831C`, recover and verify the next logical portion with its environment/effect dependencies explicit, then continue the rest of the 2,996-byte routine. Keep the broader player movement/combat, battle lifecycle, frontend/audio/runtime, and matching/data-layout work active. The complete game decompilation remains unfinished.
