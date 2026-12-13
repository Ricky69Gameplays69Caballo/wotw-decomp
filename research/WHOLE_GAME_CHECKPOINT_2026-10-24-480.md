# Whole-game checkpoint 480 — application input presentation loop

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified structural first draft for `func_8000F520` at `0x8000F520` (1,812 bytes). The notes capture its repeated viewport/render loop, polling of controller buttons across pad slots, localized input/status text, loop termination conditions, region-specific frame-rate selection, and a second timed text/fade presentation.
- The screen's exact purpose, controller mapping, text meanings, and thresholds remain unknown; the entry is a control-flow sketch and placeholder, not an executable translation.
- Registered the entry in the candidate address map. Refreshed inventory bookkeeping only; no verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,437 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 183 unverified candidates (83,880 bytes); 268 assembly fallbacks (357,624 bytes).

## Next work

Continue address-order recovery with `Render__9FE_CLabel` (`0x8001085C`, 1,536 bytes), the next non-padding assembly fallback. Preserve the no-verification constraint.
