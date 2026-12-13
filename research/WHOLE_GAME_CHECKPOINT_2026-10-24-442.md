# Whole-game checkpoint 442 — special-effects rendering first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a readable **first draft** for `func_800BA20C` (416 bytes). It follows the render-target gate, queries target dimensions, configures and performs a GX texture copy, resets the associated small state records, and restores texture/TEV/Z state.
- Checkpoint 441 added a **first draft** for `PSR_SFX_InitSpecialEffects` (244 bytes), allocating effect pools, clearing the tables, resetting counters, seeding the channel table and setting the allocation cursor.
- Checkpoint 440 added **first drafts** for `func_800BA6BC` (488 bytes, channel-run allocator) and `func_800BA8A4` (512 bytes, effect animation-record setup). Existing drafts in this group are `func_800BAAA4` (84 bytes) and `func_800BAAF8` (864 bytes).
- The six effect-related bodies are all `RECONSTRUCTED_UNVERIFIED`. Only the inventory script was run to classify candidate source. No candidate verifier, compiler, or original-source build was run.
- `func_800BAE78` and `func_800BAF00` remain existing verified routines and were not duplicated.

## Current inventory

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 / 2,387 verified functions, 319,600 verified total-code bytes, 38.77% verified game-code byte coverage, 92 unverified candidates (21,472 bytes), and 308 assembly fallbacks (419,048 bytes). Verified totals did not change. The whole-game rebuild remains incomplete and nonmatching.

## First-draft limits / next work

The `func_800BA20C` candidate composes several recovered GX and renderer routines. Its texture-copy parameters and side-effect ordering follow the assembly, but the full composition has not been checked. `PSR_SFX_InitSpecialEffects` assumes the allocator and memory-clear calls represented in the candidate source. `func_800BA6BC` reconstructs channel gap hints and cursor updates from instruction flow; its invariants and unusual capacity/error path remain unchecked. `func_800BA8A4` depends on that allocator and the inferred shared-record layout. `func_800BAAF8` still uses inferred pool, metadata, and transform meanings. Do not count these candidates as verified behavior.

Next, trace callers into `func_800BAAF8`, map buffer ownership and initialization order, then continue on assembly fallbacks outside this effect subsystem. Keep first drafts labeled unverified.
