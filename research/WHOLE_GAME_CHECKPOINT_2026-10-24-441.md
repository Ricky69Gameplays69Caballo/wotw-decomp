# Whole-game checkpoint 441 — special-effects setup first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a readable **first draft** for `PSR_SFX_InitSpecialEffects` (244 bytes). It conditionally allocates the effect and auxiliary pools, clears the three tables used by the effect subsystem, resets counters, seeds the first channel-span value, and sets the allocator cursor to zero.
- Together with checkpoint 440, the current draft set also includes `func_800BA6BC` (488 bytes, channel-run allocator), `func_800BA8A4` (512 bytes, effect animation-record setup), `func_800BAAA4` (84 bytes, argument-shifting wrapper), and `func_800BAAF8` (864 bytes, mesh-effect creation).
- All five effect-related bodies are still `RECONSTRUCTED_UNVERIFIED`. Only `tools/build_full_game_inventory.py` was run to classify candidate source. No behavioral verifier, compiler, or original-source build was run.
- Neighboring `func_800BAE78` and `func_800BAF00` remain their existing verified implementations; no duplicates were added.

## Current inventory

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 / 2,387 verified functions, 319,600 verified total-code bytes, 38.77% verified game-code byte coverage, 91 unverified candidates (21,056 bytes), and 309 assembly fallbacks (419,464 bytes). Verified totals did not change. The whole-game rebuild remains incomplete and nonmatching.

## First-draft limits / next work

`PSR_SFX_InitSpecialEffects` assumes the allocation calls and table clears can be represented by the candidate's current `PSR_Malloc` and `memset` declarations; it has not been compiled or exercised. `func_800BA6BC` reconstructs channel gap hints and cursor updates from instruction flow; those table invariants and its unusual capacity/error path have not been checked. `func_800BA8A4` depends on that allocator and the inferred global effect-record layout. `func_800BAAF8` still has inferred pool, metadata, and transform semantics. These drafts must not be counted as verified behavior.

Next, follow the callers into `func_800BAAF8`, map the shared globals and buffer lifetimes, and continue on assembly fallbacks outside this effect subsystem. Keep all work marked unverified until a later differential-verification pass is authorized.
