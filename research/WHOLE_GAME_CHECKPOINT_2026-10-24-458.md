# Whole-game checkpoint 458 — localized overlay renderer first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_8001F698` at `0x8001F698` (424 bytes) in `research/unverified_candidates.cpp`.
- The routine maps mode values 1–7 to text IDs `0xCE`–`0xD4`, obtains the paired string `0x91`, configures the renderer, draws a flat panel, and renders both strings using the observed renderer parameters.
- The function's user-facing purpose and mode labels are unknown. It relies on original text and renderer helpers, and assumes the caller supplies a valid mode because the original body passes its selected string pointer directly to `strcpy`.
- Added an inventory-only address association to `research/unverified_candidates.ld`.

## Inventory snapshot

The refreshed inventory reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 110 unverified candidates (31,568 bytes), and 291 assembly fallbacks (408,952 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. This draft is not established as correct or matching.

## Next work

Continue reconstructing the remaining missing routines as clearly labeled drafts, retaining uncertainties and the no-verification constraint.
