# Whole-game checkpoint 223 — event-bank initialization

Recovered and integrated `func_800BD464` (140 bytes), the event-system initializer. Its verifier passed 32 pristine-DOL runs from distinct randomized memory states, comparing the full 0x8400-byte affected memory region, globals, saved registers, and stack. The DOL memset routine ran in both executions.

Revalidated the event-bank cluster: cleanup `func_800BD3C0` (87 cases), worker `func_800BD1E0` (66), dispatcher `func_800BD340` (68), and loader `func_800BCFBC` (75). Original-source build, inventory refresh, and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1437 (281484 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 261068 / 771,668 bytes (33.8316%)
- Assembly fallback: 592 routines / 478636 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `01c7a1f41e6471984393cae90062a25ec906dd6c45da97ecde54a7650e8d22e6`
- `research/event_bank_loader_candidates.ld`: `21de148891483ecd13ddff9d5119ee9d6d55b81deca07ce11af881c5e8c29bc5`
- `tools/verify_event_bank_init.py`: `155826250608b23e25a2780e91821020a8cb73829eb3c75ed558523efef46154`
- `tools/verify_event_bank_cleanup.py`: `1e37d76d141b5727d9ccfc389f8397c112b3a4082c3a7752b1e05808b7ac8c01`
- `tools/verify_event_bank_worker.py`: `878ea487a80e1de31a128b148a0bb8aeecd55623f694bd41b82bcac5868be7af`
- `tools/verify_event_bank_dispatch.py`: `da9137f31eff3c4e1e1398b7aeafcbf75a5ed0a534e0766a5c69a18eb7d0fcfb`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `build/research/event-bank-init-verification.json`: `5b2ee154e9dbe96e3e320dc7f6c632548a310d37b93a3732421fde2858dd60fb`
- `build/research/event-bank-cleanup-verification.json`: `3e3f67395c4ae8681cd2e79b9cc5f1611b2b4edf79f86bf7769a6017aff52522`
- `build/research/event-bank-worker-verification.json`: `6fd18b201f09a02528d49387503813e6f5ef4a31893ca670142c70387a9e9a8c`
- `build/research/event-bank-dispatch-verification.json`: `33a777185772d65ac703dc607b1ae409355c4876d09e12fb6413ff09b1c3077a`
- `build/research/event-bank-loader-verification.json`: `ed63478565342d291e91868554809abc2b43306bc7ae4a9485a25249d223474b`
- `build/original-build/original_build_manifest.json`: `087f321a84a15284221f6ef02faec52296a39e5afd6f27f5bd906853859ba16d`
- `research/FULL_GAME_PROGRESS.json`: `52039808ccddf61120234a4decbda0aa52bf3a23248a08ecaaf2ae535f4b2348`
- `research/MERGED_DECOMP_PROGRESS.json`: `a8bec34ac88f00eed8c07b0ed90681657bee3063f70de9cf56b30cffd957cbb2`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue event-bank recovery with `func_800BD4F0`, then resume broad whole-game recovery and original DOL matching/layout. Full decompilation remains unfinished.
