# Whole-game checkpoint 483 — frontend selector lifecycle

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Inspected the 672-byte assembly span at `0x80011E6C` and split it at the observed second prologue (`0x80011F2C`): `func_80011E6C` is a 192-byte mode-indexed frontend selector initializer, while `func_80011F2C` is a 480-byte selector child animation/render updater.
- Added explicitly unverified structural drafts and address mappings for both entries. Callers construct two instances with modes 0 and 1. The selector's exact UI meaning and several fields remain provisional.
- Refreshed inventory bookkeeping only. No verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,439 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 188 unverified candidates (87,688 bytes); 265 assembly fallbacks (353,816 bytes).

## Next work

Continue address-order recovery with `func_80012434` (`0x80012434`, 948 bytes), the next non-padding assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
