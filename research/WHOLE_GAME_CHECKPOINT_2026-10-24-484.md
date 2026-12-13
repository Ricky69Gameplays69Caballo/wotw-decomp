# Whole-game checkpoint 484 — frontend eleven-item selector

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 948-byte fallback starting at `0x80012434` using observed function prologues into three entries: `func_80012434` (196 bytes), local entry `func_800124F8` (240 bytes), and local entry `func_800125EC` (504 bytes).
- Added structural first-draft notes and inventory-only address mappings. The assembly supports an eleven-child sprite/control widget: initialization wires frontend GDS/shader data; one routine refreshes eligible children according to a global state table; the other animates a selected child's pulse/transform and bounded per-child counters. The exact widget identity and field meanings remain unknown.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or game runtime was run.

## Inventory snapshot

2,441 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 191 unverified candidates (88,636 bytes); 264 assembly fallbacks (352,868 bytes).

## Next work

Continue address-order recovery with `func_80012E94` (`0x80012E94`, 2,620 bytes), the next assembly fallback without a candidate entry in this region. Preserve the no-verification constraint.
