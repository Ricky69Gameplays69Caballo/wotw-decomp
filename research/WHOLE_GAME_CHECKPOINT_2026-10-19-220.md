# Whole-game checkpoint 220 — event-bank load dispatch

Recovered and integrated `func_800BD340` (124 bytes), the async event-bank load dispatcher. Its DOL comparison passed 68 cases across inactive/active loading and zero/nonzero callback outcomes. Compared callback/control-flow trace, complete 0x338-byte context, saved registers and stack. Callback and downstream routines were intercepted at matching boundaries.

Re-ran the preceding `func_800BCFBC` (548-byte loader) verifier after composing the new dispatcher; all 75 cases still pass. The file-size/allocation callbacks, logger, `sprintf`, context-pool allocator and start-state check are controlled in both runs; `strcpy` executes from the DOL. The start-state check is held at zero to avoid asynchronous file loading.

Original-source build passed. Inventory refresh passed; 13-input reconciliation passed. Build remains relocatable/nonmatching, with no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1434 (280828 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 260412 / 771,668 bytes (33.7466%)
- Assembly fallback: 595 routines / 479292 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `cd7a44dabf8823718c265a454f51a417e688f9eccdbe4fd7a54f08be73cc417f`
- `research/event_bank_loader_candidates.ld`: `02ba74dba7dd92192a58efacc9ad414849e0ddead2f0779e07bd7af73846dcac`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `tools/verify_event_bank_dispatch.py`: `da9137f31eff3c4e1e1398b7aeafcbf75a5ed0a534e0766a5c69a18eb7d0fcfb`
- `build/research/event-bank-loader-verification.json`: `a380ffc8d43888204889a88c9eb3ca6ce6996ec649067866e20d362f40c7449b`
- `build/research/event-bank-dispatch-verification.json`: `d8c1994d6c7d324a463393df909aef6c6cd965a3ec3e7a4d65325f70fbc5b652`
- `build/original-build/original_build_manifest.json`: `8f145f5b155195518d4aad6c21451ec21da304381905728a49d48fc0cc7dc52d`
- `research/FULL_GAME_PROGRESS.json`: `37747d519aa784b2cfb47dc15744e7afd99ccb74ca39d224b0fde025fdbb5ba2`
- `research/MERGED_DECOMP_PROGRESS.json`: `2ffe5e9738b13b6ace8b31afd70de2a1149e7529cc0e5948c21aa0a0e5384952`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Recover the adjacent 352-byte `func_800BD1E0` load worker, then continue broad whole-game recovery and original DOL matching/layout. The full decompilation remains unfinished.
