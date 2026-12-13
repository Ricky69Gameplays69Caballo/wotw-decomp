# Whole-game checkpoint 478 — application render dispatcher

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified structural first draft for `APP_Render__Fv` at `0x8000D2B4` (1,172 bytes). The assembly dispatches on global application mode, sets up viewport/render-list state, handles menu/transition paths, and in gameplay orders player render-state preparation, HUD/environment, player/event rendering, OSD, camera/viewport helpers, fade, and frame-end hooks.
- Registered the routine in the candidate address map. The source entry is a documentation marker/placeholder, not an executable translation.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,437 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 181 unverified candidates (75,864 bytes); 270 assembly fallbacks (365,640 bytes).

## Next work

Continue with `APP_Process__Fv` (`0x8000D8D4`, 6,204 bytes), the next non-padding assembly fallback in `asm/text_0x8000d204.s`. Preserve the no-verification constraint.
