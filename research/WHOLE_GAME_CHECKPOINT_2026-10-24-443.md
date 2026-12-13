# Whole-game checkpoint 443 — allocator and interface effects drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a readable **first draft** for `PSR_Malloc` (160 bytes). It returns null for zero size, calls the primary allocator callback at `0x8018887C` when present, otherwise calls the fallback at `0x80188878`, reports a null fallback result, and reports when neither callback is installed. The assembly does not read the alignment or flags arguments.
- Added a readable **first draft** for `PSR_SFX_RenderInterfaceFlat` (376 bytes). It builds the 0x18-byte helper descriptor, derives two power-of-two scale values for the `0xFFFF` selector case, copies and adjusts four color alpha bytes, and forwards the render arguments to `func_800B40C4`.
- The effects work from checkpoints 440–442 remains in `research/unverified_candidates.cpp`: `func_800BA20C`, `PSR_SFX_InitSpecialEffects`, `func_800BA6BC`, `func_800BA8A4`, `func_800BAAA4`, and `func_800BAAF8`.
- These first drafts are all `RECONSTRUCTED_UNVERIFIED`. Only the inventory script was run to classify candidate source. No candidate verifier, compiler, or original-source build was run.

## Current inventory

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 / 2,387 verified functions, 319,600 verified total-code bytes, 38.77% verified game-code byte coverage, 94 unverified candidates (22,008 bytes), and 306 assembly fallbacks (418,512 bytes). Verified totals did not change. The whole-game rebuild remains incomplete and nonmatching.

## First-draft limits / next work

`PSR_RegisterMalloc` is an existing verified setter for the primary callback at `0x8018887C`; the secondary pointer at `0x80188878` has no other assembly references in the current search. `PSR_SFX_RenderInterfaceFlat` now follows the verified `func_800B40C4` two-pointer/four-float signature, but its source-level integer argument meanings and composition have not been checked. Keep both candidates unverified.

Next, inspect callers of `PSR_SFX_RenderInterfaceFlat` to identify its integer inputs and check the secondary allocator callback's initialization path, then continue with missing game-code fallbacks outside the effect subsystem. Do not count these candidates as verified behavior.
