# Whole-Game Decompilation Checkpoint 204 — 2026-10-19

## Completed

Extended the original audio cue lifecycle in readable C++ with three complete functions in `research/func_800C51CC_candidates.cpp`:

- `func_800C51CC` (152 bytes): resets a DSP voice record and conditionally preserves its history pointer. Verified in 512 pristine-DOL cases, including every byte-sized flag and randomized 0x100-byte records.
- `func_800C1840` (84 bytes): tears down both music voices, invoking the reset helper in order and clearing the first handle before the second helper call. Verified in 256 whole-function comparisons, including call-time global state, final globals, both records and ABI state.
- `func_800C191C` (112 bytes): resets the music engine's runtime state, clears the documented fields and restores the error sentinel to -1. Verified in 512 randomized full-state DOL comparisons, with surrounding bytes and ABI state checked.

These join the previous verified `func_800C1734` cue initializer (268 bytes, 128 cases). Its allocator remains an identically intercepted OS-backed dependency, while original voice setup helpers execute from the DOL. All four functions are integrated into the current original-source relocatable build. Build succeeded, inventory refreshed and 13-input reconciliation passed. No matching-DOL or hardware playback validation was performed.

## Whole-game inventory

- Catalogued routines: 2,381
- Complete verified routines: 1,416 (276,788 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 256,372 / 771,668 bytes (33.2231%)
- Assembly fallback: 610 routines / 483,332 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 157
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest unchanged: SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Evidence hashes

- `research/func_800C51CC_candidates.cpp`: `4389e122c0cadb59efc57c7fa744049a0cd9dd6fa342c75105c9e91e951d3878`
- `research/func_800C51CC_candidate.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_func_800C51CC.py`: `8bd913b85bdde02a3d3ca352631c048aca022af9adcb4694d6f55aeb1326f8c8`
- `tools/verify_func_800C1840.py`: `e95382315ad4898f5fc952df579f57322d461e9e81137aec952239bf5a402661`
- `tools/verify_func_800C191C.py`: `97a218a64e0d83a99df20abc36cbf19d10cb71cb4a0a8513f1720835b7e0b1f4`
- `tools/build_original.py`: `8038927cb79c1b310801f731bcf9050fcde121466d4db301ec83b988e82559f4`
- `tools/build_full_game_inventory.py`: `922dac6109b5ada23c6fc6fd18dee9a9a921927a9efbba0cfde58689d3f2acd3`
- `research/GAME_AUDIO.md`: `3e8e6456bded316e93a53d9fd890c021f7fe92787c7cb9dc78084cad6c2326f8`
- `build/research/func-800c51cc-verification.json`: `0562b699f4281f601b4fe63382937e6b3ba356ca375bb9ed97b085dfded1251b`
- `build/research/func-800c1840-verification.json`: `444c99af1d07e762df9782c661f04934f354b638dd3d6b633dbef1b8477fecd8`
- `build/research/func-800c191c-verification.json`: `09fa874913a689244adeef64064aa90cc382e650194a4c191d5a3f827d9b5212`
- `build/research/func_800C1840_verified.elf`: `232cf45508a973c808b7c1ff674c7eb7948ce96e2d4a8d59d3fcd3c6c8077ef6`
- `build/research/func_800C191C_verified.elf`: `232cf45508a973c808b7c1ff674c7eb7948ce96e2d4a8d59d3fcd3c6c8077ef6`
- `build/original-build/original_build_manifest.json`: `5185dc3265ee04b59c90d44cd90ee4a47b84cd69b2e90a49bead2b92415375d0`
- `research/FULL_GAME_PROGRESS.json`: `0c07d3217d713aa13f8d5ce06e193248cefe59c768ab42fadbf70cedaf529bcc`
- `research/FULL_GAME_PROGRESS.md`: `3531c725156cd8ca3327484d55d0b69f9de1ef963c2e868650c1ff720bd952cd`
- `research/MERGED_DECOMP_PROGRESS.md`: `57e7543a75d4b09d9b3c265d1100c47eed740ce6998eff540abb43c7125f6da0`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Continue from the recovered audio state and cue paths into neighboring stream routines, and resume the unresolved `DoesAttackConnect` reaction/damage/event handling. Keep recovery broad across gameplay, engine, frontend, arenas, scene/rendering, SDK/runtime and original layout/linking. The whole-game objective remains in progress; the current relocatable object is not a matching DOL.
