# Whole-Game Decompilation Checkpoint 192 — 2026-10-19

## Completed

Recovered and integrated `func_800C94CC` (80 bytes), a front-end open/error wrapper. It clears the shared error word at `0x80259F48`, calls `func_800C7888(path)`, and returns that result. If the result is `-1` and the helper set a nonzero error, it writes the error through the output pointer; all other paths preserve the output word. DOL differential verification passed 256 combinations of helper results, errors, and initial output values. It checked the helper argument and pre-call cleared error, returned value, final global and output word, stack, SDA and callee-saved GPRs. The helper was intercepted identically in both runs and is independently verified in the inventory. Original-source relocatable build and 13-input reconciliation succeeded. The whole DOL remains unmatched.

## Whole-game inventory

- Catalogued routines: 2381
- Complete verified routines: 1408
- Verified code: 275860 bytes, including 20416 SDK/runtime bytes
- Game-specific code: 255444/771668 bytes (33.1028%)
- Assembly fallback: 618 routines / 484260 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/func_800C94CC_candidates.cpp` SHA-256: `46983dd23b7d81d6eef305801e2efe37ff1a50cd3727fe2f5c6f31c1169375cb`
- `research/func_800C94CC_candidate.ld` SHA-256: `950ca38544e25d9e2c31839a753a6d4366a2f39bdfc3f4d46be2f95556cb2369`
- `tools/verify_func_800C94CC.py` SHA-256: `db1c2f492d6d76db333fa65da8d1914ceeda9020502ebe4499d625b22e055bfc`
- `tools/build_original.py` SHA-256: `e5fb744553600e0648a7711c10a7e9966b8e965f0b04d89c5f028e50d97be27c`
- `tools/build_full_game_inventory.py` SHA-256: `45b83e9f5f14b9d5205e84c775662d041585a733273e3eb95354cc41fd4b3b2a`
- `build/research/func-800c94cc-verification.json` SHA-256: `2eff27fc35184ee2bb55fde285bde54c9d683ffb1b0b729872af1e1de353fe74`
- `build/original-build/original_recovered_all.o` SHA-256: `b8e3a243caf33eb3db0d06edc7eb8db87136399a7e27a7fe5afca55ff8d8b249`
- `build/original-build/original_build_manifest.json` SHA-256: `89573b55ae9bea6a26a1c640cdcd33bbf6a25bce128adb887b3f452e5741f2c9`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `1ec30aaff58c1b4ecf43fdda4dadf31a2a069ce7edf5561c579a68a815044aa5`
- `research/FULL_GAME_PROGRESS.md` SHA-256: `7ca39f994be2236e3d5a09f85d72cf1eae5593b2abf054531e3dfcf92e42b811`
- `research/MERGED_DECOMP_PROGRESS.md` SHA-256: `83df1ba30b05d36ec0c2687ed0656419c2eaf02c526bb4052543cfa693029809`
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
