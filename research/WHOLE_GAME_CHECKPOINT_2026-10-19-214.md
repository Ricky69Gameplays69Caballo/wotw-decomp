# Whole-Game Decompilation Checkpoint 214 — 2026-10-19

## Completed

Recovered and integrated `func_800BC4E4` as a complete readable 424-byte clip predicate in `research/renderer_clip_test_candidates.cpp`. It calls the transformed-box helper at `0x800BCB68`, tests four renderer planes against the selected bounds corners, updates the clip call/reject counters and corner scratch, and returns the clip result. Differential verification passed 576 pristine-DOL cases with `func_800BCB68` intercepted identically.

Composed the new predicate into the complete 460-byte `PSR_ClipAndAddObjectToRenderList` candidate. Whole-routine differential verification passed 1,440 pristine-DOL scenarios. Comparisons covered transform call arguments, return value, all queue counters and arrays, parent pointer field, clip counters and corner scratch, callee-saved GPRs and stack. The remaining 556-byte transformed-box helper `func_800BCB68` was intercepted identically for original and candidate execution.

Original-source build manifest remains current; full-game inventory refresh and 13-input reconciliation passed. The new clip predicate is recorded in the verified inventory, for one additional routine and 424 bytes. The parent render-list routine was already credited at checkpoint 213; this composition adds dependency-chain evidence without additional parent routine credit.

## Whole-game inventory

- Catalogued routines: 2,384
- Complete verified routines: 1,429 (279,136 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 258,720 / 771,668 bytes (33.5274%)
- Assembly fallback: 600 routines / 480,984 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/renderer_clip_add_candidates.cpp`: `51bd4d0d38f41fd2b874a2051f1126c755c2ebc9270191a766006f85d90169d9`
- `research/renderer_clip_add_candidates.ld`: `f1397ec286a514448b4004a0a809b73e17013a3b40d7c9787ffd4b7c28ed6c69`
- `research/renderer_clip_test_candidates.cpp`: `05863152d66082bb30add9047002ed5233e58b9cc1886101ceef30cfcb6001e5`
- `research/renderer_clip_test_candidates.ld`: `3bcafb8a56977211187392253521b87d98b54ebe12cab0065e2b6aa3db7c860d`
- `tools/verify_renderer_clip_add.py`: `a9f6cce28753cae30924b6630b03dcad3543d2b9553e6f8b4a3c47b832b3402d`
- `tools/verify_renderer_clip_test.py`: `031047f50ac00d2cd07d5a71d8f7eb178b59a7c4b80ad10164501a3347f67c75`
- `build/research/renderer-clip-add-verification.json`: `0f3e874472791fc680e40bd44feb6a4ad2a6d995181b904accc17107c6ca70c7`
- `build/research/renderer-clip-test-verification.json`: `94b62621e299fd56409d40b9e41428078eb9b2da8768f27cdb309ba0ef7ed962`
- `build/original-build/original_build_manifest.json`: `d26644b524493a74d71ea5e400b94b5836cf05cbbb1becfeeeda6afdf1df4ebd`
- `research/FULL_GAME_PROGRESS.json`: `b1cc85f93f9b30f7b3ed99c1ed7dbe3c4ba0548d0bc09de7a3144d2a9b6bb1ae`
- `research/FULL_GAME_PROGRESS.md`: `e08a445438f83ab56f2cb5cba3ad8879b3fc6098addf321ed9863a4447d4a3f2`
- `research/MERGED_DECOMP_PROGRESS.json`: `a24b137218588f884a73c66319649e0ffdfc6b6687ff64364074815d24b81ff3`
- `research/MERGED_DECOMP_PROGRESS.md`: `ead5219e748027faba45107368f0b3bc64a2288886a04d4b418caec0dd7e0977`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue the whole-game objective. Recover `func_800BCB68` to close the renderer clip-check dependency chain, then continue broad recovery of combat reactions/events, collision and movement, other scene/rendering routines, engine/bootstrap, arenas, frontend, audio, SDK/runtime, data layout, and original linking.
