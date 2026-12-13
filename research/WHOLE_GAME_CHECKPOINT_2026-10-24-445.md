# Whole-game checkpoint 445 — renderer material color first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added / accounted

- Added an explicitly **unverified first draft** for `func_800B2124` (492 bytes) in `research/unverified_candidates.cpp`. Assembly inspection indicates it searches each object's render slots for property `0x0B`, then updates material color data as packed 5:6:5 words, RGB triplets, or RGB fields at four-byte strides, followed by a cache flush.
- `PSR_SetObjectAlpha` (460 bytes), also present as a first draft in `research/unverified_candidates.cpp`, is now included in refreshed inventory counts. It was not reflected in checkpoint 444's inventory snapshot.
- Earlier first drafts `PSR_Malloc`, `PSR_SFX_RenderInterfaceFlat`, and `func_800B5FF4` remain unverified.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 97 unverified candidates (23,348 bytes), and 303 assembly fallbacks (417,172 bytes). Verified counts and coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. All new source remains a first draft and contributes no verified credit. The whole-game rebuild remains incomplete and nonmatching.

## Next work

Continue drafting missing game-specific routines from assembly, marking every body unverified. Prioritize substantial game logic after the current renderer helpers; avoid running verification or build steps until the user asks to verify drafts.
