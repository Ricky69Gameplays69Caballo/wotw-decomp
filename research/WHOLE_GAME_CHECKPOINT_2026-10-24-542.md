# Whole-game checkpoint 542 — audio event start draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided draft for `func_800C316C` (`0x800C316C`, 3,448 bytes) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800C316C_FIRST_DRAFT.md`. This is a first-pass model of channel allocation, sound-range lookup, sound-record setup, and event-handle ownership. Register arguments, audio record fields, secondary sound behavior, and several helper contracts remain provisional.
- Verified progress remains 1,631 / 2,488 routines and 38.64% of game-code bytes. The generated inventory remains stale and excludes draft-only checkpoints 530–542.

## Verification policy

The new source body is explicitly marked UNVERIFIED and has not been compiled or executed. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into source drafts marked UNVERIFIED. Keep draft estimates separate from verified counts and coverage.
