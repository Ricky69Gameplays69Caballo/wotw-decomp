# Whole-game checkpoint 538 — asynchronous resource-read draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an assembly-guided draft for `func_800C2808` (`0x800C2808`, 468 bytes including its local completion callback at `0x800C29D0`) to `research/unverified_candidates.cpp`.
- Added `research/FUNC_800C2808_FIRST_DRAFT.md`. The draft follows its callback-driven file reads, DMA scratch staging, ARQ copies, and completion polling. Callback ABI and DMA edge behavior remain uncertain.
- Verified progress remains 1,631 / 2,488 routines and 38.64% of game-code bytes. The generated inventory remains stale and excludes the draft-only checkpoints 530–538.

## Verification policy

The new body is explicitly unverified and unbuilt. No verifier, compiler, build, emulator, runtime, or inventory generator was run.

## Next work

Continue translating remaining assembly fallbacks into source drafts marked UNVERIFIED. Keep draft estimates separate from verified counts and coverage.
