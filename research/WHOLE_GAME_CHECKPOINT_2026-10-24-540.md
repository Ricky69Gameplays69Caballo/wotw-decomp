# Whole-game checkpoint 540 — audio channel release draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided draft for `func_800C40A0` (`0x800C40A0`, 384 bytes) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800C40A0_FIRST_DRAFT.md`. The draft follows channel lookup, object-list scanning, stop/release transitions, and optional owner-channel handling. Several raw global fields remain unnamed.
- Verified progress remains 1,631 / 2,488 routines and 38.64% of game-code bytes. The generated inventory remains stale and excludes draft-only checkpoints 530–540.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into source drafts marked UNVERIFIED. Keep draft estimates separate from verified counts and coverage.
