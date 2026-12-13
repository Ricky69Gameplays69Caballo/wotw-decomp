# Whole-game checkpoint 471 — Cabin event and render routines

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 4,604-byte Cabin span at `0x8006B0E0` into six inventory entries: effect updater (264 bytes), event progression/state handler (2,476 bytes), renderer (1,820 bytes), a 32-byte state callback, and two short return leaves (4 and 8 bytes).
- Added clearly labeled **FIRST DRAFT / unverified** source for each entry. The drafts capture the effect timers and integration, broad event phases and player animation advancement, the five-object render/lighting pass, and the small callback return behavior.
- The long event and render bodies are structural summaries: exact state branches, transforms, record layouts, and some helper ABIs remain open. None is claimed to match the original.
- Refreshed the inventory only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,420 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 155 reconstructed-unverified candidates (60,100 bytes) and 279 assembly fallbacks (381,404 bytes). The one-function / 984-byte verified-coverage discrepancy remains unresolved.

## Next work

Continue from the refreshed inventory with the next Cabin assembly fallback, `func_8006C5A8` at `0x8006C5A8` (1,564 bytes). Maintain the no-verification constraint.
