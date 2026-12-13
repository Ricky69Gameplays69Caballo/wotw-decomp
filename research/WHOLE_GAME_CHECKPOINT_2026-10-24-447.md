# Whole-game checkpoint 447 — formatted-text renderer first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_800B48DC` (364 bytes) in `research/unverified_candidates.cpp`. It formats text into a local buffer, reads the formatted-text descriptor's font/height/color/alignment fields, applies the center/right and vertical offset branches, measures string width with `func_800B4800`, and calls the original low-level `TJ_RenderString` entry at `0x800B4664`.
- The variadic argument save area is compiler-ABI-sensitive. This draft uses `va_start` / `va_list` and does not claim to reproduce the DOL's PPC GPR/FPR save-area layout. No test was run.
- The `func_80007ABC` save-card draft and `func_800B2124` material-color draft from checkpoint 446 remain unverified.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 99 unverified candidates (24,308 bytes), and 301 assembly fallbacks (416,212 bytes). Verified counts and coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. The new candidate contributes no verified credit; the whole-game rebuild remains incomplete and nonmatching.

## Next work

Continue recovering missing game-specific routines and preserve uncertainty in first-draft comments. Do not run candidate verification or build steps until requested.
