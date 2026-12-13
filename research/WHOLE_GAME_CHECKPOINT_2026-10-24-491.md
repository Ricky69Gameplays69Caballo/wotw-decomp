# Whole-game checkpoint 491 — participant validation and selection input

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `func_8001F840` (`0x8001F840`, 652 bytes), a four-participant frontend configuration classifier. It counts participant slot states, checks mode-dependent constraints and returns small status values; exact enums and matrix meaning remain unresolved.
- Added an explicitly unverified first-draft description for `func_8001FE7C` (`0x8001FE7C`, 692 bytes), a participant-indexed frontend selection input handler. It checks action IDs, plays frontend sound 5 and adjusts per-slot values through a shared table; action and table semantics remain provisional.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 212 unverified candidates (122,328 bytes); 254 assembly fallbacks (319,176 bytes).

## Next work

Continue address-order recovery with `func_80020234` (`0x80020234`, 632 bytes), currently the next substantive assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
