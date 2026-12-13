# Whole-game checkpoint 481 — frontend label rendering

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified structural first draft for `Render__9FE_CLabel` at `0x8001085C` (1,536 bytes). The draft maps base control setup, localized label/suffix assembly, reveal/animation scalars, text measurement and multiline alignment, style/color/scale adjustments, formatted rendering, and state restoration.
- Exact label fields, control flags, and animation globals remain provisional. The source entry is a documentation marker/placeholder, not an executable translation.
- Registered the function in the candidate address map and refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,437 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 184 unverified candidates (85,416 bytes); 267 assembly fallbacks (356,088 bytes).

## Next work

Continue address-order recovery with `func_80011730` (`0x80011730`, 1,600 bytes), the next non-padding assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
