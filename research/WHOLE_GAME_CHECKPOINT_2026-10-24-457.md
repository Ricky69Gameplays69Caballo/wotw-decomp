# Whole-game checkpoint 457 — record lookup routine first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_800A1240` at `0x800A1240` (336 bytes).
- The routine checks a context header, obtains a record array through the original `func_8009EB20`, scans at most 127 fixed 0x40-byte records, applies an optional six-byte key comparison (except for the sentinel at `0x801EFB70`), and compares each record's name against a maximum 32-byte NUL-terminated query. It writes the matching record index and returns 0, returns -3 for a zero context header, and -4 for the sentinel/no-match paths.
- Original key comparison remains a call to `func_800C91D4`; record and context semantics/error labels are inferred from the assembly.
- Added the inventory-only address association in `research/unverified_candidates.ld`.

## Inventory snapshot

The refreshed inventory reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 109 unverified candidates (31,144 bytes), and 292 assembly fallbacks (409,376 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. This draft is not established as correct or matching.

## Next work

Continue converting the remaining assembly routines to clearly labeled first drafts, prioritizing routines with reconstructable state and control flow. Preserve the no-verification constraint.
