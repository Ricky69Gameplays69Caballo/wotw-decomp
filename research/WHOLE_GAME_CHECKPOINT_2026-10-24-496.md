# Whole-game checkpoint 496 — participant attribute cycling

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `func_80021604` (`0x80021604`, 588 bytes). Frontend actions 7/8 cycle a per-slot byte at +0x3398 through four values in modes 0/1 or two values in mode 2, then update a repeated widget using resource IDs 0xBE..0xC1. The attribute and resource labels remain unidentified.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 218 unverified candidates (127,672 bytes); 248 assembly fallbacks (313,832 bytes).

## Next work

The next assembly fallback is the large `func_8002195C` at `0x8002195C` (25,792 bytes), in `asm/text_0x8001009c.s`. Inspect its internal entry points before describing its behavior. Preserve the no-verification constraint.
