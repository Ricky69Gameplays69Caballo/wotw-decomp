# Whole-game checkpoint 500 — PSMTXInverse first draft

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Read the 200-byte `PSMTXInverse` routine at `0x80092928` and translated its 3x3 cofactor math, output stride, zeroed fourth column, singular-matrix return, and no-write singular path into a scalar C first draft in `research/unverified_candidates.cpp`.
- Registered the symbol in `research/unverified_candidates.ld`, so inventory classifies the candidate as unverified source rather than an assembly fallback.
- Added `research/PSMTXInverse_FIRST_DRAFT.md` documenting the recovered behavior and unresolved fidelity issues.
- This is not bit-exact: the DOL uses paired-single fused operations and `fres` with Newton refinement; the draft uses scalar float operations and division. No routine verifier, compiler, candidate build, emulator, or runtime was run.
- Refreshed inventory bookkeeping only.

## Inventory snapshot

2,482 functions; 1,631 verified functions (318,616 bytes; 38.64% of game code); 256 candidate-source functions (186,668 bytes); 240 assembly fallbacks (254,836 bytes).

## Next work

Continue with a manageable assembly fallback and mark any unverified transcription clearly. Keep `PSMTXInverse` in the first-draft state until paired-single rounding and reciprocal behavior are modeled and a differential verification is explicitly authorized.
