# Whole-game checkpoint 537 — frontend resource loader draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided draft for `func_800C23C8` (`0x800C23C8`, 460 bytes) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800C23C8_FIRST_DRAFT.md`. It records the observed path rewrite, small DVD-entry cache, object allocation path, and loader call. Cache-full behavior, class semantics, and the indirect loader ABI remain uncertain.
- Verified progress remains 1,631 / 2,488 routines and 38.64% of game-code bytes. The generated inventory remains stale and excludes the draft-only checkpoints 530–537.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into source drafts marked UNVERIFIED. Keep draft estimates separate from verified counts and coverage.
