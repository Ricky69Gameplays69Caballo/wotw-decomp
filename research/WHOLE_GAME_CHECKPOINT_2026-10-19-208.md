# Whole-Game Decompilation Checkpoint 208 — 2026-10-19

## Completed

Recovered the scene renderer's fixed-slot pool operations in readable C/C++:

- `func_800AEBD4` (76 bytes) resets the pool cursor, allocates `capacity * 64` bytes with 16-byte alignment, stores the backing pointer and invokes the pool initializer.
- `func_800AEC50` (92 bytes) reserves fixed 64-byte slots, advances the cursor when the unsigned capacity check succeeds, and calls the verified diagnostic helper on overflow.

Differential verification passed 40 initializer cases across capacity-shift and returned-pointer values, plus 592 allocator boundary and deterministic random cases including unsigned wraparound. The verifier checks global state, return values, service arguments, callee-saved GPRs and stack. Diagnostic, allocation and pool-init service boundaries were intercepted identically.

The original-source relocatable build succeeded. Inventory integration recognizes both routines; 13-input reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1425 (278,040 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,624 / 771,668 bytes (33.3853%)
- Assembly fallback: 604 routines / 482,080 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_pool_candidates.cpp`: `61d7def00d3ef992078d42b46cb4ca61ecd8c270fd06923c552e02caff5d63ee`
- `research/renderer_pool_candidates.ld`: `0e64261c23397bf977622c5fab6ce585e52a6adc4e103d1da1a17ee27ff8202a`
- `tools/verify_renderer_pool_candidates.py`: `45d45528ab76e198dcf2f0588228a9992869772ad1b060d6aa4b7b7f2df7b6da`
- `tools/build_original.py`: `1b4d40bddfa28f1aa87b17a9b686c33a4d81571ac972621fd1cb224c31cf1ff3`
- `tools/build_full_game_inventory.py`: `c59e029c95e0366bc8f89f5969b91be92ae3d418c4971b030012c7bf08cd68d1`
- `build/research/renderer-pool-candidates-verification.json`: `e2710259240df5a985f56c2efb8a924c6ba04d347290c8daa2794146daeb718e`
- `build/original-build/original_build_manifest.json`: `bad77871c7b4b29b891c46d9c2e69242cb4cc5c9f1c2f24672c8969a07b3eb99`
- `research/FULL_GAME_PROGRESS.json`: `9457ecb428336c0cf83365edb5f069f7cf9569647f59ee31510bdb5b63032af4`
- `research/FULL_GAME_PROGRESS.md`: `abcc6330cc3b43831d5c0a3c95497333cecde30891d538087fc7bb6712c7befc`
- `research/MERGED_DECOMP_PROGRESS.json`: `57202d6f8c9b5702febd1406919a5edae7a21e9e76c6bf7988755fdee407cef4`
- `research/MERGED_DECOMP_PROGRESS.md`: `4fb49178adbdf0d46f66be92e02e2de355050e277d604fe9ae9e175597bd9849`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue whole-game recovery across high-impact combat, scene/rendering, collision/movement, engine, arenas, frontend, audio, SDK/runtime and original matching/build-layout work. `DoesAttackConnect` remains assembly-backed, as do most catalogued routines.
