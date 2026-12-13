# Whole-game checkpoint 466 — Market event update and helper first drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for the Market arena event update entry at `0x80071E5C`. It models the phase-2 player proximity/shock path, movement and landscape-collision call, plus the phase-specific orbit/follow positioning.
- Static flow revealed that the inventory's former 1,812-byte span contained three return-terminated entry blocks: `0x80071E5C` (1,516 bytes), `0x80072448` (128 bytes), and `0x800724C8` (168 bytes). Added separate provisional source entries for the two embedded helpers, including scene-object render submission and compact output-record construction.
- Helper names, ABI and field meanings remain partly inferred. The calls into the original DOL are retained. No candidate verifier, compiler, original-source build, or runtime was run.
- Refreshed inventory bookkeeping, which now recognizes the three entry addresses separately.

## Inventory snapshot

2,393 total functions; 1,631 verified functions; 318,616 verified total-code bytes; 298,200 verified game-specific bytes (38.64%). There are 122 unverified candidates (41,468 bytes) and 285 assembly fallbacks (400,036 bytes). The one-function / 984-byte verified-coverage discrepancy relative to checkpoint 460 remains unresolved.

## Next work

Continue drafting remaining missing routines. Keep all new source explicitly unverified until a separate verification pass is authorized.
