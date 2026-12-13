# Whole-game checkpoint 501 — input-axis transform first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Recovered the visible behavior of `func_80098D84` (`0x80098D84`, 424 bytes): signed-byte dead-zone adjustment on two axes, radial magnitude comparison, scaling to the configured radius, and byte stores.
- Replaced its previous forward declaration in `research/unverified_candidates.cpp` with a first-draft C translation. The radius/dead-zone arguments are sign-extended as bytes, matching the `extsb` instructions.
- Registered the routine in `research/unverified_candidates.ld` and wrote `research/FUNC_80098D84_FIRST_DRAFT.md`.
- This draft uses `sqrtf` and integer truncation where the original uses a Gekko reciprocal-square-root sequence followed by `fctiwz`. Exact rounding and exceptional values are unresolved. No verifier, compiler, candidate build, emulator, or runtime was run.
- Refreshed inventory bookkeeping only.

## Inventory snapshot

2,482 functions; 1,631 verified functions (318,616 bytes; 38.64% of game code); 257 candidate-source functions (187,092 bytes); 239 assembly fallbacks (254,412 bytes).

## Next work

Continue translating remaining assembly fallbacks into explicitly unverified first drafts. Keep all matching and runtime claims open until verification is authorized and performed.
