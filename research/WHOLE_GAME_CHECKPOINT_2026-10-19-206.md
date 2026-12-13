# Whole-Game Decompilation Checkpoint 206 — 2026-10-19

## Completed

Recovered the upstream asynchronous audio block reader and completed the stereo DMA path in readable C/C++: `func_800C1E2C` (352 bytes), its local read-completion callback `lbl_800C1F8C` (84 bytes), `func_800C1FE0` (340 bytes), local callbacks `lbl_800C2134` (4 bytes) and `lbl_800C2138` (116 bytes). The 4-byte no-op callback is an exact instruction match. `lbl_800C2138` retains the verified original `func_800C21AC` transition helper. Together with the prior 116-byte scanner `func_800C2244`, this recovers the reader-to-scan-to-stereo-transfer control flow.

The DOL differential suites passed:

- `func_800C1E2C`: 512 whole-function cases across cue and block boundaries, both buffers, aligned sizes, success/failure results, callback pointers, global state and ABI.
- `lbl_800C1F8C`: 320 callback cases for error and successful completion, composing the original scanner and DMA submitter.
- `func_800C1FE0`: 640 whole-function cases comparing both transfer traces and resulting state.
- `lbl_800C2138`: 512 callback cases comparing channel completion and transition behavior.
- `lbl_800C2134`: exact 4-byte instruction match.

DVD/ARQ/cache services, queue allocation, logging and the SDA completion trampoline were intercepted with documented deterministic effects. The original `func_800C2244` scanner and `func_800C1FE0` transfer function execute within callback composition tests; hardware disc/DMA operation and audible output were not tested. The full original-source relocatable build succeeded and 13-input reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1422 (277,800 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,384 / 771,668 bytes (33.3542%)
- Assembly fallback: 607 routines / 482,320 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- Original-source modules: 160
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Source build: success; object remains relocatable and nonmatching. No boot/play validation.

## Evidence hashes

- `research/audio_dma_candidates.cpp`: `e5ac0ebc50f7fa02db36a6c14c4bf88de0750437ca8f14d29a9ef131d687ccd0`
- `research/audio_dma_candidate.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_audio_dma.py`: `33018a477d77f1ed021585b2b30099306ec12c6c1c0b87b4a3a771b31806c6b7`
- `research/audio_reader_dma_candidates.cpp`: `b105e180b009484542225774f2a1dfe13797b47204f4ed1ccd581c8731b803f0`
- `research/audio_reader_dma_candidate.ld`: `7c66af3f3e74c39beecae9fa16db9dc7e62965dedcda2c1c70e0278bff16bcd9`
- `tools/verify_audio_reader_dma.py`: `8dace5025abdf2dc537c789a4b8084880c12b7ac176a353fbd9995a3d886f424`
- `tools/build_original.py`: `ca9cafd643418bf77140df1cc9d428f11e9e8d8c4269f19a7304c946459c8a37`
- `tools/build_full_game_inventory.py`: `c3471df01c493906065153ff454ab0a56484fc2970d632ae501b16251b009dfa`
- `research/GAME_AUDIO.md`: `6047e29621daf563340339c29bbab8278edf84222b65cea189405655ccd2b6a8`
- `build/research/audio-dma-verification.json`: `ede07ae2b40b9256e0b5dc19574caab0c047a882d11ebd3c173f885988017f64`
- `build/research/audio-reader-dma-verification.json`: `f75465ce4c62386f14f57bdeb36f97315647abf43b99c8d664358f6a88c62fcd`
- `build/original-build/original_build_manifest.json`: `8832095c5e8b1f7b3261d563e182bc169cbc9c2408c09de11e7ca6f497804b46`
- `research/FULL_GAME_PROGRESS.json`: `30dbe0760fefe6c8bfbfcec80d2535ee3dcf87ed469cdde37d07bf4bdbeb3f71`
- `research/FULL_GAME_PROGRESS.md`: `1f60d0f41b44626ce1be0e6d58ef6e31576ce73833bcada0865721a9ef979653`
- `research/MERGED_DECOMP_PROGRESS.json`: `85eca7ef3c1cf09af25c85d404d8eed4b18dbe338cd6420e21186bdeb95730b3`
- `research/MERGED_DECOMP_PROGRESS.md`: `039a4370a2ba3531548dfa0b765076aac1385376d30b1adff22973f12c249f56`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Return to the high-impact gameplay backlog, including the remaining `DoesAttackConnect` reaction, damage and event branches; keep coverage broad across player/combat, collision/movement, engine/bootstrap, arenas, frontend, scene/rendering, platform/runtime and original build/layout. This whole-game objective remains incomplete.
