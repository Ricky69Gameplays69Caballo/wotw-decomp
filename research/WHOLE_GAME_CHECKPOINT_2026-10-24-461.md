# Whole-game checkpoint 461 — Ship geometry update first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_80074404` at `0x80074404` (408 bytes), in the Ship arena subsystem.
- It walks three geometry slots, initializes the original geometry iterator, adjusts each returned record's halfword by half of the slot state, conditionally skips slots unless state is `0x1000`, then clears processed state.
- Iterator structure and field meanings remain provisional. The body calls original DOL helpers at `0x800B1B00` and `0x800B1EC4`. It has not been compiled or compared against the DOL.
- Added an explicit 0x198-byte function boundary to the inventory. The following local code beginning at `0x8007459C` remains assembly fallback.

## Inventory snapshot

The latest bookkeeping output reports 2,389 functions, 1,631 verified functions, 318,616 verified total-code bytes, and 298,200 verified game-specific bytes (38.64%). There are 114 unverified candidates (34,764 bytes) and 289 assembly fallbacks (406,740 bytes).

The verified count and bytes are one function / 984 bytes lower than checkpoint 460. This changed during inventory regeneration after the new assembly boundary was split. The source of that accounting difference has not been resolved and must be reconciled before using this snapshot as a coverage comparison. No verifier, compiler, original-source build, or runtime was run; only inventory bookkeeping was refreshed.

## Next work

Continue drafting missing game-specific arena, gameplay, collision, and renderer routines. Preserve the no-verification constraint. Reconcile the verified-coverage accounting change when doing inventory maintenance, without running candidate verifiers.
