# Whole-game checkpoint 232 — descriptor application and renderer scale

Recovered and integrated `func_800BEDA4` (224 bytes), which applies descriptor-selected ranges to event channels and invokes the renderer scale helper. Differential verification passed 62 cases across variable object/renderer channel counts and sentinel/ranged descriptors, with the float-range and channel-scale helpers composed as candidate code.

Also recovered `func_800C5590` (164 bytes), the renderer scale setter called by the event animation path. Its differential verification passed 78 cases covering the global enable state, registry lookup, inactive records, scale clamping, signed values, and global multipliers. Logger and lookup boundaries were intercepted consistently.

The original-source build passed with both additions. Inventory refresh and 13-input reconciliation passed. Build remains relocatable/nonmatching; no boot/play validation.

## Inventory

- Catalogued routines: 2,385
- Complete verified routines: 1,447 (283,916 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 263,500 / 771,668 bytes (34.1468%)
- Assembly fallback: 583 routines / 476,204 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Evidence hashes

- `research/event_bank_descriptor_apply_candidates.cpp`: `ad088e04f3c02990465b5ed8f59414f994c24650e067e5fe67243a66703a22dd`
- `research/event_bank_descriptor_apply_candidates.ld`: `b53e15c94b8531c375f0b8cea99d0899e90de283f71264ac42f15097f6923e7f`
- `tools/verify_event_bank_descriptor_apply.py`: `fc2590bd158994e796569c044244887a88d36b0f8836f41717b9ed1a88420b53`
- `research/event_renderer_scale_candidates.cpp`: `b1a11fd561d87f5438c9b5ef0bf84dcde164d347972e0222c0bd224eb96e8c43`
- `research/event_renderer_scale_candidates.ld`: `3b69d4b58b437b980d17350955d7749e2683571ac2d62fd93c77f4e93e2a3807`
- `tools/verify_event_renderer_scale.py`: `418d1c62d90c37990f2aa6186f9567515ddf3d0ee28f09ecb36b57ccc2707125`
- `tools/build_original.py`: `bc91fe73dc2fd71add59c2294de0e7f47891c94505a1f3bad94b5f13db24b8d3`
- `tools/build_full_game_inventory.py`: `ae730ccc56d456d2f89e467a3e19469e179c6dc5e07e84b6b16408ace653c6b1`
- `build/research/event-bank-descriptor-apply-verification.json`: `cd58888d0c02fef108079e50e613728c1079e00b8e6bf18aa6276f4f95816b65`
- `build/research/event-renderer-scale-verification.json`: `bf6a19d7cdbb00277be0f4fb6e13469c097de30be4afadc67e339eba31e2cc02`
- `research/FULL_GAME_PROGRESS.json`: `2d88566ce19ca18528364771913b72bd78edf2ec9109f743aed8e7e232614fbc`
- `research/MERGED_DECOMP_PROGRESS.json`: `3e9691a27a9ab8813e9c3f57843645f29908183d886bf3cc1ad6d0f7c74f2260`

## Next work

Continue `func_800BD8D0` (2,464 bytes) by recovering its remaining renderer state helpers (`func_800C5634`, `func_800C5710`, and related resource paths), then expand the initializer differential coverage. Whole-game decompilation remains unfinished.
