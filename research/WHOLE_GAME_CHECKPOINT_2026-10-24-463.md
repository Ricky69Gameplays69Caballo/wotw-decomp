# Whole-game checkpoint 463 — Ship event collision handler first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_80074920` at `0x80074920` (1,276 bytes), a Ship arena event/collision handler.
- The draft reads the event actor and position, applies the supplied movement offset, checks staged arena bounds using the recovered `func_80074E1C` helper, zeros horizontal movement on contact, and checks timer windows that call the original pancake response routine and set per-player cooldown bytes.
- State values, event record shape, box-array offsets, and player fields are taken literally from assembly but remain semantically provisional. The draft calls original DOL functions at `0x80074E1C` and `0x80043A90`; no compile or comparison was run.

## Inventory snapshot

The refreshed inventory reports 2,391 total functions, 1,631 verified functions, 318,616 verified total-code bytes, and 298,200 verified game-specific bytes (38.64%). There are 117 unverified candidates (36,940 bytes) and 288 assembly fallbacks (404,564 bytes).

The generated verified count and bytes remain one function / 984 bytes lower than checkpoint 460. This unresolved inventory discrepancy is unchanged and is not a verification result. No candidate verifier, compiler, original-source build, or runtime was run; only inventory bookkeeping was refreshed.

## Next work

Continue drafting the remaining game-specific arena, gameplay, collision, renderer, and frontend routines. The Ship routines around `0x80074404`–`0x80074920` now have drafts, while other local and global routines remain assembly fallback.
