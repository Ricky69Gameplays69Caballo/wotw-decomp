# Whole-game checkpoint 446 — save-card state worker first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_80007ABC` (596 bytes) in `research/unverified_candidates.cpp`. Static reading shows a three-state memory-card worker: it probes/mounts and opens a card file, advances to a later save/load phase, reads the file and queries free blocks, then updates per-channel status fields and flags. The DOL helper calls are preserved by address. Structure-field meanings and several error labels remain inferred.
- The renderer material-color draft `func_800B2124` from checkpoint 445 and the alpha setter draft remain unverified.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 1,632 verified functions out of 2,387, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77% of game code), 98 unverified candidates (23,944 bytes), and 302 assembly fallbacks (416,576 bytes). Verified counts and coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. The candidate remains a first draft and contributes no verified credit; the full rebuild remains incomplete and nonmatching.

## Next work

Continue recovering missing game-specific routines from assembly and preserve uncertainty in names and structure layouts. Do not run candidate verification or build steps until requested.
