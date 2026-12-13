# Whole-game checkpoint 485 — level-selection state and render paths

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 2,620-byte fallback beginning at `0x80012E94` at assembly prologues into `func_80012E94` (172 bytes), local `func_80012F40` (920 bytes), and local `func_800132D8` (1,528 bytes).
- Added structural first drafts and address mappings. The first entry advances a short resource-backed sequence; the second updates a level-selection state machine, including level cycling and transition handling; the third sets up/submits level-selection render objects and localized presentation. Resource layouts, state names, and object roles remain provisional.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or game runtime was run.

## Inventory snapshot

2,443 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 194 unverified candidates (91,256 bytes); 263 assembly fallbacks (350,248 bytes).

## Next work

Continue address-order recovery with `func_80018234` (`0x80018234`, 680 bytes), the next fallback in this assembly module without a candidate entry. Preserve the no-verification constraint.
