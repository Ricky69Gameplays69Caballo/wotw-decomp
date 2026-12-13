# Whole-game checkpoint 489 — frontend controller state machine

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 6,948-byte fallback beginning at `0x8001BC08` at observed entry prologues into `func_8001BC08` (156 bytes), local `func_8001BCA4` (820 bytes), and local `func_8001BFD8` (5,972 bytes).
- Added explicitly unverified structural drafts and address mappings for a frontend controller constructor, its child-widget initializer, and its per-frame state handler. Assembly shows a multi-branch state machine with state values through `0x19`, widget callbacks, controller input, selection fields, frontend sounds, and timed transitions. Exact menu identity and state/slot semantics are not known.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,448 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 203 unverified candidates (113,008 bytes); 259 assembly fallbacks (328,496 bytes).

## Next work

Continue address-order recovery with `func_8001D72C` (`0x8001D72C`, 5,548 bytes), the next fallback in this assembly module. Preserve the no-verification constraint.
