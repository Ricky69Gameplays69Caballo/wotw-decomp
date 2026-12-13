# Whole-game checkpoint 222 — event-bank cleanup

Recovered and integrated `func_800BD3C0` (160 bytes), which releases a pending request, removes its context from the 256-entry registry, and invokes the supplied cleanup callback. Differential verification passed 87 pristine-DOL cases covering request handles, registry positions, missing entries, and duplicate pointers. Compared callback traces, all registry entries, full context, saved registers, stack, and callback return state. Request-release and cleanup callbacks were intercepted identically.

Revalidated the neighboring load worker (`func_800BD1E0`, 66 cases), dispatcher (`func_800BD340`, 68 cases), and loader (`func_800BCFBC`, 75 cases). Original-source build, inventory refresh, and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1436 (281344 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 260928 / 771,668 bytes (33.8135%)
- Assembly fallback: 593 routines / 478776 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `25b6a194fa80b673009ba228d0c63e6293adfa8d5f02846259a5598f906510b4`
- `research/event_bank_loader_candidates.ld`: `70045d6c88c6204fef686f944be7e46c579bc08eda8c6dfbf762cde05b0afe37`
- `tools/verify_event_bank_cleanup.py`: `1e37d76d141b5727d9ccfc389f8397c112b3a4082c3a7752b1e05808b7ac8c01`
- `build/research/event-bank-cleanup-verification.json`: `6ddf9daec79a7142a3be7e245c3a7a94cdb6d177c54c43229f51748c5b6c8053`
- `tools/verify_event_bank_worker.py`: `878ea487a80e1de31a128b148a0bb8aeecd55623f694bd41b82bcac5868be7af`
- `tools/verify_event_bank_dispatch.py`: `da9137f31eff3c4e1e1398b7aeafcbf75a5ed0a534e0766a5c69a18eb7d0fcfb`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `build/research/event-bank-worker-verification.json`: `c36450f55483ade450439ffea63e9b430a0032d21a5433f9cdc41e3ccb0a3af3`
- `build/research/event-bank-dispatch-verification.json`: `b7202d3874baa277445035d183fc1ea87fc0e8524ad317f75587c2d0ad132643`
- `build/research/event-bank-loader-verification.json`: `cb377df6f427a31501ac2a8c2a60bcb0395c94248f44144b646355aaa06be1fc`
- `build/original-build/original_build_manifest.json`: `8101c23d5b5e537c005593816a5289747cabb93781b6a7dd0cbbb9f7b530dc64`
- `research/FULL_GAME_PROGRESS.json`: `3eb50f3fb13ae52729e7d566405b689c525f78db41ef1435546fff754d4f4dc9`
- `research/MERGED_DECOMP_PROGRESS.json`: `0bddca63fc2efc625c48320ba0de73a1ab72340490e26204325be0527947482b`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue adjacent event-bank recovery at `func_800BD464`, then resume broad whole-game source recovery and original DOL matching/layout. Full decompilation remains unfinished.
