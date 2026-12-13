# Whole-game checkpoint 482 — frontend selector entries

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Inspected the 1,600-byte fallback previously listed at `0x80011730` and identified two separate code entries: `func_80011730` (376 bytes), a mode-to-embedded-label configuration routine, and a local body at `0x800118A8` (1,224 bytes) that renders label children and updates a six-entry selector/list presentation.
- Added explicitly unverified structural first drafts for both entries and registered their addresses. Their purpose and field semantics remain provisional; these are markers/sketches, not executable translations.
- The inventory now counts the local entry separately (total functions increased by one). Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,438 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 186 unverified candidates (87,016 bytes); 266 assembly fallbacks (354,488 bytes).

## Next work

Continue address-order recovery with `func_80011E6C` (`0x80011E6C`, 672 bytes), the next non-padding assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
