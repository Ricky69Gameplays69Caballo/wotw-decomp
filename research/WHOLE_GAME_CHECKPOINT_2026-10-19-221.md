# Whole-game checkpoint 221 — event-bank load worker

Recovered and integrated `func_800BD1E0` (352 bytes), the event-bank load worker. Differential verification passed 66 pristine-DOL cases across sync/async I/O, one-to-five records, varied relative pointers/counts, item types, and I/O success/failure. It compared helper arguments and path, logs, manager/record/context memory, saved registers, stack, and return state. `strcpy`/`strlen` ran from the pristine DOL; synchronous/asynchronous I/O and logging were intercepted at matching boundaries.

Revalidated adjacent `func_800BD340` (124 bytes) in 68 cases and `func_800BCFBC` (548 bytes) in 75 cases. Original-source build passed; inventory refresh passed; 13-input reconciliation passed. Build remains relocatable/nonmatching, with no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1435 (281180 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 260764 / 771,668 bytes (33.7923%)
- Assembly fallback: 594 routines / 478940 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `6450df7f86df5f475ebcd740081ffb612c6fbd69fb360d19f2c7c1721a728fc8`
- `research/event_bank_loader_candidates.ld`: `b4a2eca9d81d4854a187e041eb1b211239317de12eeca9b300ec051247e8ca32`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `tools/verify_event_bank_dispatch.py`: `da9137f31eff3c4e1e1398b7aeafcbf75a5ed0a534e0766a5c69a18eb7d0fcfb`
- `tools/verify_event_bank_worker.py`: `878ea487a80e1de31a128b148a0bb8aeecd55623f694bd41b82bcac5868be7af`
- `build/research/event-bank-loader-verification.json`: `5464beb1f1d5cb87346ac5080259f1d3dba8a76f10d906a2be34bde396727375`
- `build/research/event-bank-dispatch-verification.json`: `542f7b3baeb251673631cdfdd3a480b851792cd34dce90ba26404fd3dafe7fb7`
- `build/research/event-bank-worker-verification.json`: `3b3316ffda575c987c2c42cdddc67ace925d7fd6c897d560d1f13ad44f69e0e8`
- `build/original-build/original_build_manifest.json`: `5a7fdb40ca1c75f022998e32c362b82862d5eb59e20674e982ffc9992501d044`
- `research/FULL_GAME_PROGRESS.json`: `24cd14ed86a65363e10c22bf5f736ddf7ed418d0815a347f8ee363458bec48ea`
- `research/MERGED_DECOMP_PROGRESS.json`: `06eaf7eb78f3e4d620021c9b938303a1546c9fe69d35aef7c531c23d931d7f28`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue adjacent event-bank recovery at `func_800BD3C0`, then resume broad whole-game recovery and original DOL matching/layout. Full decompilation remains unfinished.
