# Whole-Game Decompilation Checkpoint 207 — 2026-10-19

## Completed

Recovered `func_800A0ED4` (72 bytes), a rendering/display wrapper. It obtains display state from the existing `func_8009E36C` leaf, then calls `func_800A087C` with the original display pointer, generated state and update flags. The second routine remains a separately unresolved rendering routine; this work recovers the wrapper's complete behavior.

Differential verification passed 256 deterministic seeded pristine-DOL contexts. Both calls were intercepted identically and the verifier compared call order, all forwarded arguments, stack, callee-saved GPRs and final return register. The report is bound to DOL, candidate source, linker script, verifier and ELF hashes.

The relocatable original-source build succeeded. Inventory refresh recognizes the report and candidate; 13-input progress reconciliation passed.

## Whole-game inventory

- Catalogued routines: 2384
- Complete verified routines: 1423 (277,872 bytes including 20,416 SDK/runtime bytes)
- Game-specific verified code: 257,456 / 771,668 bytes (33.3636%)
- Assembly fallback: 606 routines / 482,248 bytes
- SDK/runtime catalogued: 355 routines / 172,972 bytes
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- Build remains relocatable and nonmatching; no boot/play validation.

## Evidence hashes

- `research/math_scene_candidates.cpp`: `d0a54018cbc7cbd4154237d4d17cb1934e22fbaf7896f89380117b14b3f599af`
- `research/math_scene_candidates.ld`: `949c15a1d562f08b2fd6c3a924b04cc94f4e77e364a7944a7828b2bb5909a0cf`
- `tools/verify_math_scene_candidates.py`: `56c53422e89e3ef6dcf619ead195c93027f21865caa88e8bc465b67d039fcfd4`
- `tools/build_original.py`: `4551c0ea5d2550e597882e454b6f603d11bc512a7385fbf93aa48f4e0903f84d`
- `tools/build_full_game_inventory.py`: `8fc0c9b38e22d9943d55432acab54bfb05ea397f3a5703153263649244dea22f`
- `build/research/math-scene-candidates-verification.json`: `24d07abd4519e2b898b4e607244d6a91060febdfb4ebe20c7eb33815d3373e35`
- `build/original-build/original_build_manifest.json`: `44f926ea9c9b4be9c2d58605bb3b68c3dd8c39456e84462006ac2550191352ec`
- `research/FULL_GAME_PROGRESS.json`: `3d6c0cce66ba781fa657e0998338f0d8d9c53b541af8bc91ca06fbb91835aa1e`
- `research/FULL_GAME_PROGRESS.md`: `689363235419715a3ae1cc18d263a3da290205a362f93a1f0b18b82b2e63540c`
- `research/MERGED_DECOMP_PROGRESS.json`: `a63249f691eba03bde7ecfe282284e368bc5e6a1b2f559aa2c38ecca7b249dbd`
- `research/MERGED_DECOMP_PROGRESS.md`: `9a370bec64fef8d985464fbd15c7a1a0253df65c1601940c6b7c248f9b33708e`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`
- `baserom.dol`: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`

## Next work

Continue the whole-game backlog across the unresolved `DoesAttackConnect` reaction/damage/event paths, movement/collision callers, rendering and scene systems, arenas, frontend, engine and audio. Keep path-level evidence distinct from complete routine recovery and maintain the original matching-build track.
