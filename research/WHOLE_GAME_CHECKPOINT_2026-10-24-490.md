# Whole-game checkpoint 490 — language layout and participant tables

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 5,548-byte fallback beginning at `0x8001D72C` at observed entry prologues into five entries: `func_8001D72C` (664 bytes), local `func_8001D9C4` (668 bytes), local `func_8001DC60` (3,596 bytes), local `func_8001EA6C` (556 bytes), and local `func_8001EC98` (64 bytes).
- Added explicitly unverified structural drafts. They document language-dependent global layout selection, controller/widget construction, extensive child layout/resource setup, a four-participant input/state helper, and a short conditional helper call. Exact UI identity and many object fields remain unknown.
- Split the next 1,004-byte span at `0x8001ECD8` into `func_8001ECD8` (1,004 bytes) and `func_8001F0C4` (64 bytes). Added first drafts describing participant-table reconciliation and the small four-record field-copy helper.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 209 unverified candidates (119,560 bytes); 257 assembly fallbacks (321,944 bytes).

## Next work

Continue address-order recovery with `func_8001F108` (`0x8001F108`, 1,424 bytes), the next fallback in this assembly module. Preserve the no-verification constraint.
