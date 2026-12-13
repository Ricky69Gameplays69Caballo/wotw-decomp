# Whole-game checkpoint 225 — event-instance constructor

Recovered and integrated `func_800BD694` (572 bytes), which reserves a 64-slot event-instance pool entry, assigns an event key, initializes shared instance fields, and invokes the event initializer. Differential verification passed 78 pristine-DOL cases across pool exhaustion, serial wrap, key collisions, flags, and initializer success/failure. Compared full pool/key-table bytes, serial, manager/record state, saved registers, stack, calls, and returns. Key-probe, logger, and event-initializer boundaries were intercepted consistently.

Revalidated the parent creator `func_800BD4F0` in 76 cases with the constructor composed in; also revalidated initializer `func_800BD464` (32), cleanup `func_800BD3C0` (87), load worker `func_800BD1E0` (66), dispatcher `func_800BD340` (68), and loader `func_800BCFBC` (75). Original-source build, inventory refresh, and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2384
- Complete verified routines: 1439 (282476 bytes including 20416 SDK/runtime bytes)
- Game-specific verified code: 262060 / 771,668 bytes (33.9602%)
- Assembly fallback: 590 routines / 477644 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_loader_candidates.cpp`: `671deba401ccc90ea41892e8ed397b8674acc6f5ff68886030752920e0c4c4bc`
- `research/event_bank_loader_candidates.ld`: `334fa51485f7bbd5ab16fd67574ccc7186c9a28d5b2b5fc73a63e93b0e74b912`
- `tools/verify_event_bank_instance.py`: `0e9983214ecff74eb50bef558ae1f6023516a7e79c3538014afbb3542bc93943`
- `tools/verify_event_bank_create.py`: `110f7547bf84008792b0f2910a33dcc52e0ec80ab2c6b6a13a789ea1bd3b5535`
- `tools/verify_event_bank_init.py`: `155826250608b23e25a2780e91821020a8cb73829eb3c75ed558523efef46154`
- `tools/verify_event_bank_cleanup.py`: `1e37d76d141b5727d9ccfc389f8397c112b3a4082c3a7752b1e05808b7ac8c01`
- `tools/verify_event_bank_worker.py`: `878ea487a80e1de31a128b148a0bb8aeecd55623f694bd41b82bcac5868be7af`
- `tools/verify_event_bank_dispatch.py`: `da9137f31eff3c4e1e1398b7aeafcbf75a5ed0a534e0766a5c69a18eb7d0fcfb`
- `tools/verify_event_bank_loader.py`: `582ccc2453a47e3785b0f0b69822d960467b064d5d39a8870dfaa16a1f32c58b`
- `build/research/event-bank-instance-verification.json`: `a69879faa6ce18153fac970ce4f795ed56780e67e8971052a7ad294d0cda911d`
- `build/research/event-bank-create-verification.json`: `4f894b8332363b96611ebdbbd902868440fe63358374e0a47e696e7b51873a78`
- `build/research/event-bank-init-verification.json`: `a45e74fd52ccb3cda2076395cbe857438b291be7a43b314727d3bfbfe907f495`
- `build/research/event-bank-cleanup-verification.json`: `c36426aafcb174814af11403d9ba7c61cd10af52d498e0d3df531fdb8df2ed55`
- `build/research/event-bank-worker-verification.json`: `0c299a228db9c51434c8df7940395767d6b2a39b4d8b427d7d7c36927c1b37e9`
- `build/research/event-bank-dispatch-verification.json`: `fdf6ca5c7ee9cdb27f28280eea3e39ac13ee9e0bffb6995014daf5fcf24d139a`
- `build/research/event-bank-loader-verification.json`: `95ce910079ca7cc97cc698a42e5409e7c81b444146cd4edce494a0d74432dd8d`
- `build/original-build/original_build_manifest.json`: `dae503f5d5082256e4d1f80473ca857f799de1e2c0f47bc26c0b8372669c23ab`
- `research/FULL_GAME_PROGRESS.json`: `7f17b1f695cd07ec4e7d98c3cf66df91c50a26e235a797f0e8f112bbdfd34749`
- `research/MERGED_DECOMP_PROGRESS.json`: `c123911e8d071a7cc02daf5f23daedaacf4e2cbdc0f40468fc0c596a167c4201`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Recover `func_800BD8D0` (2,464 bytes), the event-instance initializer, then resume broad whole-game source recovery and original DOL matching/layout. Full decompilation remains unfinished.
