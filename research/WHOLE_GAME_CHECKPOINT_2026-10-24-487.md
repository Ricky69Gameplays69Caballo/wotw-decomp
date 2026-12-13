# Whole-game checkpoint 487 — multi-slot match-setup controller

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Split the 6,092-byte assembly fallback beginning at `0x800184DC` at the observed second prologue into `func_800184DC` (156 bytes) and local `func_80018578` (5,936 bytes).
- Added explicitly unverified structural first drafts. The first initializes a frontend controller with three labels and six child controls. The second initializes those widgets and processes a multi-state, multi-player-slot match-setup flow with input, callbacks, frontend selection updates, and sound. Exact menu/class names and state/slot meanings are not established.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,444 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 197 unverified candidates (98,028 bytes); 261 assembly fallbacks (343,476 bytes).

## Next work

Continue address-order recovery with `func_80019CA8` (`0x80019CA8`, 8,032 bytes), the next fallback in this assembly module. Preserve the no-verification constraint.
