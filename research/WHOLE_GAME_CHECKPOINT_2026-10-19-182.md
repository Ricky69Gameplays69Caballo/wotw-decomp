# Whole-Game Decompilation Checkpoint 182 — 2026-10-19

## Completed

Recovered and integrated the complete 64-byte `func_800BBCE8` audio/presentation wrapper. It calls `0x800AA2E4` once with `r3 = 0`, passes the caller return address through `r4`, and supplies four zero-valued floating-point arguments. The pristine-DOL differential verifier passed 32 seeded contexts, checking the call, arguments, callee-saved GPR/FPR registers, and stack. The called service is intercepted by the test fixture.

The original-source relocatable build succeeded with 134 source modules. Inventory generation and 13-input reconciliation succeeded. This output is not a matching DOL.

## Whole-game inventory

- Total catalogued routines: 2381
- Complete verified routines: 1398
- Verified code: 275208 bytes total, including 20416 SDK/runtime bytes
- Game-specific code: 254792/771668 bytes (33.0183%)
- Assembly fallback: 628 routines / 484912 bytes
- SDK/runtime catalogued: 355 routines / 172972 bytes
- Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- SHA-256 `research/audio_screen_call_wrapper_candidates.cpp`: `c846d4f1edddd1c1e06db7d9d81dcccbb19022bc2dbf64edbc9872bd6548003e`
- SHA-256 `research/audio_screen_call_wrapper_candidates.ld`: `f6c62b2b789af7c5f11baf12da0effd3d85686f58155f4455e8c8a2275e49a6e`
- SHA-256 `tools/verify_audio_screen_call_wrapper.py`: `2bdb2e88213051b468d5c9b787471370c8618525838813969fa2c8b12c7ca4c4`
- SHA-256 `tools/build_original.py`: `cd90d256c5a6ce4638824245cb540822d41a436a2dff9fc29e5b70d15db77db8`
- SHA-256 `tools/build_full_game_inventory.py`: `7e9a7eb9abeeba854e0645ac9986df631fdc49d3f99fe24ed47d687d088dbe4d`
- SHA-256 `build/research/audio-screen-call-wrapper-verification.json`: `9485a212a55712c4b03e86847b78b046543559708e331208339758103908c998`
- SHA-256 `build/original-build/original_recovered_all.o`: `6133f6c350025af03899a231a705ff68b9cfd243aea146fc26947919db1255e2`
- SHA-256 `build/original-build/original_build_manifest.json`: `800f93b640d6b9a3f1f3bd05dfb08bf18f5954e01b2ee2714cda87f4ce1418f9`
- SHA-256 `research/FULL_GAME_PROGRESS.json`: `acef6b86ad8347b616c0ce65d2eef99b5bc292e1123866336d3360cb3398b9e5`
- SHA-256 `research/FULL_GAME_PROGRESS.md`: `2719b1aee808075b8658edb928522e229a54a5c7b5e7c68c252bed1bad10f6be`
- SHA-256 `research/MERGED_DECOMP_PROGRESS.md`: `7b654c73c631bd9db9ef74a5f7af80e28fa6403501a44547648d052adf78cf77`
- SHA-256 `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
