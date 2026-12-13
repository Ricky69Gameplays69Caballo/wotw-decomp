# Whole-game checkpoint 504 — Hell arena event update path draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Continued static recovery of the Hell arena event code and drafted `0x8006DDF0–0x8006E16C` as `Func8006DDF0_HellArenaEventUpdateDraft` in `research/unverified_candidates.cpp`.
- The translation covers BAD animation index timing, four player records, timer expiry, the three target-point distance passes, tornado release, and camera control-point acquisition.
- Added the current interpretation and raw/unconfirmed field meanings to `research/FUNC_8006DC7C_FIRST_DRAFT.md`.
- This is path-level, not a separate inventory routine. The assembly's float constants, field meanings, and service call contracts are not fully resolved. No verifier, compiler, build, emulator, or runtime was run.

## Current inventory snapshot

2,482 cataloged functions; 1,631 verified functions; 258 candidate-source functions; 238 assembly fallbacks. The Hell path drafts are not separately included in those routine counts.

## Next work

Continue the Hell special-event assembly where useful, then select the next remaining fallback. Keep drafts clearly unverified and do not run their verifiers or builds.
