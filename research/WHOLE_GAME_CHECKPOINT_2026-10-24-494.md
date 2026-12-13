# Whole-game checkpoint 494 — participant mode cycling

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `func_80020BB4` (`0x80020BB4`, 1,160 bytes). Frontend actions 7/8 cycle a mode byte through 0..2; mode-specific paths update four participant-slot widgets, resource IDs, and per-slot state bytes. Exact mode labels/resource meanings remain unknown.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 216 unverified candidates (125,920 bytes); 250 assembly fallbacks (315,584 bytes).

## Next work

Continue address-order recovery with `func_80021178` (`0x80021178`, 1,164 bytes), currently the next substantive assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
