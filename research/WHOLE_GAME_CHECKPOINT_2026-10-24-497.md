# Whole-game checkpoint 497 — frontend internal entries and arena state updater

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the former 25,792-byte fallback at `0x8002195C` into 31 internal entry points, each with its own stack/LR prologue and ending at the next entry or public symbol `0x80027E1C`. Added first-draft structural notes for frontend input handlers, localized widget/layout setup, composite control updates, audio settings behavior, and transition/render routines. Exact classes and state meanings remain unknown.
- Added an explicitly unverified first-draft description for `func_80031FBC` (`0x80031FBC`, 5,548 bytes), an arena-record state updater that advances timers/state fields, creates effects, checks bomb objects, and deactivates environment objects in selected paths.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,482 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 250 unverified candidates (159,012 bytes); 246 assembly fallbacks (282,492 bytes).

## Next work

Continue with `RenderObjects__12CEnvironment` (`0x800333C8`, 2,880 bytes), currently the next assembly fallback. Preserve the no-verification constraint.
