# Whole-game checkpoint 469 — Boxing arena first-draft recovery

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 1,200-byte Boxing inventory fallback (`0x8006977C–0x80069C2C`) into nine instruction-bounded entries.
- Added explicitly unverified first drafts for the BAD resource loader (44 bytes), BAD-entry array initializer (76 bytes), arena hit/force handler (848 bytes), animation cursor updater (204 bytes), and five short return leaves (28 bytes total).
- The hit-handler draft follows the observed adjusted actor position, arena-bound checks, force/knockdown calls, and sound calls. Its exact geometry classifications, signatures, field meanings, and floating-point details remain provisional. The cursor updater's record interpretation is also preliminary.
- Refreshed the inventory only. No candidate verifier, compiler, original-source build, or game runtime was run.

## Inventory snapshot

2,412 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 145 reconstructed-unverified candidates (52,296 bytes) and 281 assembly fallbacks (389,208 bytes). The existing one-function / 984-byte verified-coverage discrepancy remains unresolved.

## Next work

Continue from the refreshed inventory with the next remaining arena fallback, the Cabin initializer at `0x80069C2C`. Maintain the no-verification constraint.
