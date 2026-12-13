# Whole-game checkpoint 495 — participant slot cycling

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `func_80021178` (`0x80021178`, 1,164 bytes), which handles participant slot-choice cycling for frontend actions 7/8. It branches on the setup mode, adjusts per-slot state bytes, checks participant availability, and applies additional conflict/range handling in mode 2. Exact slot labels and conflict rules remain unresolved.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 217 unverified candidates (127,084 bytes); 249 assembly fallbacks (314,420 bytes).

## Next work

Continue address-order recovery with `func_80021604` (`0x80021604`, 588 bytes), currently the next substantive assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
