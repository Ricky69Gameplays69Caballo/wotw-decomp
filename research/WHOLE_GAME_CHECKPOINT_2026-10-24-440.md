# Whole-game checkpoint 440 — effect-channel allocator first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added a readable **first draft** for `func_800BA6BC` (488 bytes), which scans the effect-channel table for a contiguous run, advances the next-search cursor, and writes a remaining-run hint after a reservation.
- Added a readable **first draft** for `func_800BA8A4` (512 bytes), which caps the requested frame count at 36, reserves channel flags through `func_800BA6BC`, initializes a 0x20-byte animation record, derives texture-coordinate scales, copies frame data and optional payload, and marks the reserved flags.
- Moved the small effect memory helpers before their first use and renamed the allocator's incoming r7 parameter to `frame_count`, based on the observed register flow.
- These routines, plus existing drafts `func_800BAAA4` and `func_800BAAF8`, remain `RECONSTRUCTED_UNVERIFIED`. The inventory refresh only classifies sources; no candidate verifier, compiler, or original-source build was run.
- `func_800BAE78` and `func_800BAF00` are already verified routines in the engine candidate sources and were not duplicated or changed.

## Current inventory

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 / 2,387 verified functions, 319,600 verified total-code bytes, 38.77% verified game-code byte coverage, 90 unverified candidates (20,812 bytes), and 310 assembly fallbacks (419,708 bytes). Verified totals did not change. The whole-game rebuild remains incomplete and nonmatching.

## First-draft limits / next work

`func_800BA6BC` reconstructs the channel gap hints and cursor updates from instruction flow, but those table invariants and its unusual capacity/error path have not been behaviorally checked. `func_800BA8A4` depends on that allocator and the inferred global effect-record layout. The texture dimension helpers are already recovered; float corner cases, memory boundaries, argument types, and the full composed call path remain unverified. Do not treat these candidates as verified game code.

Next, trace callers into `func_800BAAF8` and determine the practical meanings of its pool and metadata arguments. Continue drafting neighboring missing effect/renderer routines while keeping their inventory status unverified. The next verification pass can address the allocator's contiguous-run and cursor behavior when authorized.
