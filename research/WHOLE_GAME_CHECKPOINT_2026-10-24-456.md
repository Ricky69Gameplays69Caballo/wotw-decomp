# Whole-game checkpoint 456 — viewport display routine first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_8000F15C` at `0x8000F15C` (448 bytes).
- The draft copies two static templates into stack-local viewport/render parameter blocks, performs engine/render-list initialization, loops through a counter from 0 to `0x98`, updates descriptor fields and calls the formatted-text/render helper chain, then restores the viewport path.
- The routine’s purpose and template semantics are not identified. Calls into the renderer, formatted text and engine routines remain original-DOL dependencies; argument contracts were inferred from register setup.
- Added an inventory-only address association in `research/unverified_candidates.ld`.

## Inventory snapshot

The refreshed inventory reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 108 unverified candidates (30,808 bytes), and 293 assembly fallbacks (409,712 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. The draft is not established as correct or matching.

## Next work

Continue converting missing assembly routines into clearly labeled drafts. Prioritize gameplay, arena, engine and rendering code while retaining uncertainty notes and the no-verification constraint.
