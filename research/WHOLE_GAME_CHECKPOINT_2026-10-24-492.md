# Whole-game checkpoint 492 — participant selection dispatch

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly unverified first-draft description for `func_80020234` (`0x80020234`, 632 bytes). It maps two participant selection values through a shared table, then selects one of many embedded records and invokes its callback with the participant index. Table entries and callback meanings remain unresolved.
- Earlier in this pass, also documented `func_8001F840` (participant setup classifier) and `func_8001FE7C` (participant selection input handler) as first drafts.
- Refreshed inventory bookkeeping only. No candidate verifier, compiler, original-source build, or runtime was run.

## Inventory snapshot

2,452 functions; 1,631 verified functions; 318,616 verified total-code bytes (33.02%); 298,200 verified game-specific bytes (38.64%); 213 unverified candidates (122,960 bytes); 253 assembly fallbacks (318,544 bytes).

## Next work

Continue address-order recovery with `func_800204AC` (`0x800204AC`, 1,228 bytes), currently the next substantive assembly fallback in `asm/text_0x8001009c.s`. Preserve the no-verification constraint.
