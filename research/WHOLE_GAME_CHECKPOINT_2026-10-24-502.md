# Whole-game checkpoint 502 — EXI array transfer first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Translated `ReadArrayUnlock` (`0x800A27C8`, 324 bytes) into a first-draft C body in `research/unverified_candidates.cpp`.
- The draft records channel selection, the two observed address encodings, the five-byte command, per-channel staging-buffer fields, the three `EXIImmEx` calls, deselect, and the `-3` error result.
- Added the source address mapping and `research/READARRAYUNLOCK_FIRST_DRAFT.md`.
- EXI transfer direction and return semantics are recorded from the literal call arguments/branches; the higher-level protocol meaning remains unresolved. No verifier, compiler, candidate build, emulator, or runtime was run.
- Refreshed inventory bookkeeping only.

## Inventory snapshot

2,482 functions; 1,631 verified functions (318,616 bytes; 38.64% of game code); 258 candidate-source functions (187,416 bytes); 238 assembly fallbacks (254,088 bytes).

## Next work

Continue on the remaining fallbacks with source drafts that make the assembly behavior more readable. Keep each draft explicitly unverified and do not run its verifier or build.
