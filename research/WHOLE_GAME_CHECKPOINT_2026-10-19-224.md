# Whole-game checkpoint 224 — event creation

Recovered and integrated `func_800BD4F0` (420 bytes), the event-instance creation/orchestration routine. Its differential verifier passed 76 pristine-DOL cases covering capacity limits, out-of-range logging, inferred/explicit types, duplicate-child cleanup, lower-level creation failure/success, event-list insertion, and owner counters. Compared all dependency arguments/traces, manager and record contents, event list, counters, object state, global scratch, ABI state, stack, and return. External formatting, logging, child cleanup, interrupt restore, and lower-level creation boundaries were matched.

Revalidated the adjacent event-system initializer (`func_800BD464`, 32 full-state cases), cleanup (`func_800BD3C0`, 87 cases), load worker (`func_800BD1E0`, 66), dispatcher (`func_800BD340`, 68), and loader (`func_800BCFBC`, 75). Original-source build, inventory refresh, and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1438 (281904 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 261488 / 771,668 bytes (33.8861%)
- Assembly fallback: 591 routines / 478216 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `bd504773e6f6bfc73ca699bd3f0a55477fef67476a4c101b509e2c4dd9aad566`
- `research/event_bank_loader_candidates.ld`: `5043f1db8a6ec65166d82a98eead4d550eed5ff9c203c78822e3efb69655d377`
- `tools/verify_event_bank_create.py`: `885f04b5859ba76d96ef64949222a7fd119c9c6742ebfa5e3fbeaef0b13fb336`
- `build/research/event-bank-create-verification.json`: `0b81fcba855dea5715a94aa9c39fdaa31281c674ca12578593f25d35504393a0`
- `tools/verify_event_bank_init.py`: `155826250608b23e25a2780e91821020a8cb73829eb3c75ed558523efef46154`
- `build/research/event-bank-init-verification.json`: `2490d1ff48137fa8158b8d24de90e0af56f8fd9b26e2ffe626e37e8839b0c09c`
- `tools/verify_event_bank_cleanup.py`: `1e37d76d141b5727d9ccfc389f8397c112b3a4082c3a7752b1e05808b7ac8c01`
- `build/research/event-bank-cleanup-verification.json`: `f35a5a330a468f62bd78afbb885e7bf0a8a452dd8bf928d1077baa8e8a47bf52`
- `tools/verify_event_bank_worker.py`: `878ea487a80e1de31a128b148a0bb8aeecd55623f694bd41b82bcac5868be7af`
- `build/research/event-bank-worker-verification.json`: `7fb19095ca95a72f7eb6a035f3aab8ecf75cb8e9530d9bdad1a61877dbdaf80d`
- `tools/verify_event_bank_dispatch.py`: `da9137f31eff3c4e1e1398b7aeafcbf75a5ed0a534e0766a5c69a18eb7d0fcfb`
- `build/research/event-bank-dispatch-verification.json`: `c67ddb4381280ce3d8e9d26a0001cd124d40b45e2a8a7e6ff26c815f7c14513f`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `build/research/event-bank-loader-verification.json`: `81c83e796b2c2628619a4c0b7f9faae045d3f2824528e31d27a500f627dcaef4`
- `build/original-build/original_build_manifest.json`: `cac99cfcdb1576032a7fdd431ee622ce3c3df21661f31670963d01f7429382b2`
- `research/FULL_GAME_PROGRESS.json`: `87604f4d4537e46b7866a6a460cc6c7a20d786d801f24d5ee6bb9dd6bfbbb1a7`
- `research/MERGED_DECOMP_PROGRESS.json`: `2e5ea67f77f679048bdeda535d2b2c477cc144fdd3384c14044469af5595a7f6`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Recover the next event-bank helper, `func_800BD694`, then continue broad whole-game recovery and original DOL matching/layout. Full decompilation remains unfinished.
