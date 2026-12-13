# Whole-game checkpoint 488 — multi-participant frontend state handler

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 8,032-byte fallback beginning at `0x80019CA8` at observed entry prologues into `func_80019CA8` (164 bytes), local `func_80019D4C` (904 bytes), and local `func_8001A0D4` (6,964 bytes).
- Added explicitly unverified structural drafts and address mappings. The entries initialize a frontend controller and its embedded labels/controls, then process a four-slot, multi-state frontend flow. The large state handler covers states through `0x19` and visibly dispatches widget callbacks, checks input, changes selection data, plays frontend sounds, and advances/resets transitions. The exact menu identity and state/slot names remain unknown.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,446 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 200 unverified candidates (106,060 bytes); 260 assembly fallbacks (335,444 bytes).

## Next work

Continue address-order recovery with `func_8001BC08` (`0x8001BC08`, 6,948 bytes), the next fallback in this assembly module. Preserve the no-verification constraint.
