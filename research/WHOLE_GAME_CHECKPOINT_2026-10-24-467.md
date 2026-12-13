# Whole-game checkpoint 467 — Banquet arena setup and event first drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added explicitly **unverified first drafts** for four Banquet arena entries that had been grouped into one assembly fallback span:
  - `LoadAndInitialiseData__10CBanquetSE` at `0x80065BF4` (208 bytes): geometry IDs, character-set load, frame count, and baseline fields.
  - `func_80065CC4` at `0x80065CC4` (296 bytes): FPS-scaled timer, arena vectors and event counters.
  - `func_80065DEC` at `0x80065DEC` (152 bytes): counter cleanup and removal of camera control points.
  - `func_80065E84` at `0x80065E84` (980 bytes): event bounds, player knockdown/force path, and a provisional swept-segment check.
- Split entry addresses using the prologue/return structure visible in the assembly and recorded each in the inventory-only linker map. The 980-byte event helper deliberately remains an approximate first draft; exact field semantics and edge-case geometry are unresolved.
- No verifier, compiler, original-source build, or game runtime was run. Only inventory bookkeeping was refreshed.

## Inventory snapshot

2,396 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 126 unverified candidates (43,104 bytes) and 284 assembly fallbacks (398,400 bytes). The one-function / 984-byte verified-coverage discrepancy relative to checkpoint 460 remains unresolved.

## Next work

Continue translating the remaining assembly fallback routines into clearly labeled first drafts. Keep the current no-verification constraint.
