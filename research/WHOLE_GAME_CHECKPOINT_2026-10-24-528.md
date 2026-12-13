# Whole-game checkpoint 528 — frontend state and layout drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Replaced placeholder `func_80021E58` (`0x80021E58`, 476 bytes) with an assembly-guided participant-input dispatcher and return-state mapping draft.
- Replaced placeholder `func_80022034` (`0x80022034`, 616 bytes) with a language-sensitive layout/resource-state draft.
- Added `research/FUNC_80021E58_FIRST_DRAFT.md` and `research/FUNC_80022034_FIRST_DRAFT.md`.
- Both routines were already counted as candidate source. Inventory remains 1,631 verified, 265 candidate-source routines, and 237 assembly fallbacks out of 2,488 total; verified coverage remains 38.64%.

## Verification policy

Both bodies are explicitly unverified and unbuilt. No verifier, compiler, build, emulator, or runtime was run.

## Next work

Continue translating the remaining placeholders and assembly fallbacks. Keep drafts visibly marked unverified and report verified coverage separately.
