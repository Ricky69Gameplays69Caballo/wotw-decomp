# Whole-game checkpoint 444 — two-stage TEV setup first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a readable **first draft** for `func_800B5FF4` (388 bytes), which configures two TEV stages, two TEV color registers, two swap tables, stage color/alpha inputs and operations, and both stage orders.
- The candidate sequence follows the immediate arguments and color words visible in `asm/text_0x800a3b3c.s`. Its GX callees are already recovered elsewhere; this body itself is not differentially checked.
- The `PSR_Malloc` and `PSR_SFX_RenderInterfaceFlat` first drafts from checkpoint 443 remain `RECONSTRUCTED_UNVERIFIED`. No candidate verifier, compiler, or original-source build was run.

## Current inventory

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 / 2,387 verified functions, 319,600 verified total-code bytes, 38.77% verified game-code byte coverage, 95 unverified candidates (22,396 bytes), and 305 assembly fallbacks (418,124 bytes). Verified totals did not change. The whole-game rebuild remains incomplete and nonmatching.

## First-draft limits / next work

`func_800B5FF4` is a fixed call sequence, but pointer lifetimes, exact SDK semantics and interaction with the current GX state were not exercised. Do not count this candidate as verified behavior.

Continue with other missing game-specific assembly routines and retain unverified status for all drafts. Also trace callers of `PSR_SFX_RenderInterfaceFlat` for argument meanings and inspect where the secondary `PSR_Malloc` callback at `0x80188878` is initialized.
