# Whole-game checkpoint 219 — event-bank loader

Recovered and integrated `func_800BCFBC` (548 bytes), the PSH/PSK event-bank loader. Differential verification passed 75 pristine-DOL cases spanning missing/invalid files, missing allocator, ordinary and fallback allocation success/failure, occupied registry slots, callback traces, all registry bytes, complete context, buffer flags, fallback globals, saved registers and stack. The harness intercepted file-size/allocation callbacks, logger, `sprintf`, context-pool allocation, and the start-state check; `strcpy` ran from the pristine DOL. The start-state check was held at zero to avoid starting asynchronous file loading.

The original-source build succeeded, inventory refresh succeeded, and 13-input reconciliation succeeded. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1433 (280700 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 260284 / 771,668 bytes (33.7300%)
- Assembly fallback: 596 routines / 479420 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `16f9c2e632712e40c82e2ad66832fe68deb06117b64bd49648715f09ec8ff4ea`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `build/research/event-bank-loader-verification.json`: `e10ac792f220b39bfc24e8a53145c860a3ea6de0e0b40dd151c30a633388a1d1`
- `build/original-build/original_build_manifest.json`: `cf61c2410ec7fdc4a68bf5d2a5e3ea2ea942df12034ce20aad56f0fa8f97a798`
- `research/FULL_GAME_PROGRESS.json`: `05469b0a1948bc4e75237519eadd45da5931495541edfd90d52cce3a301bbe75`
- `research/MERGED_DECOMP_PROGRESS.json`: `921ec901b425597b069814a96cbb0d3af9b1d90172aa630fc7db0036fb858aeb`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue adjacent renderer recovery after `func_800BCFBC`, then resume broad recovery across combat, collision/movement, scene rendering, engine/bootstrap, arenas, frontend, audio, SDK/runtime, and data layout. Continue original DOL matching/linking work; full decompilation remains unfinished.
