# Whole-game checkpoint 453 — cabin event callback first drafts

Date: 2026-10-24  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Work added

- Added an explicitly **unverified first draft** for `func_8006A8AC` at `0x8006A8AC` (948 bytes). It models the five conditional geometry-offset slots, the special `0x2900` case, submesh/vertex iteration, and clearing consumed slots.
- Added an explicitly **unverified first draft** for the unlabeled adjacent body at `0x8006AC60` (816 bytes), using the address-derived name `func_8006AC60`. It models the cabin trigger bounds, player freeze/hat knock-off/state update, event camera-point cleanup, and facing rotation.
- Added both address associations to `research/unverified_candidates.ld`. Geometry iteration, player animation, math, hat and camera helpers remain calls into the original DOL. Several player/global structure offsets and the callback ABI remain provisional.
- The inventory refresh now splits the formerly over-wide 1,764-byte `func_8006A8AC` fallback into the 948-byte entry and the 816-byte address-derived entry. This is an inventory boundary correction based on the assembly return at `0x8006AC5C` and the next body at `0x8006AC60`; it does not mean the drafts have been verified.

## Inventory snapshot

The refreshed `research/FULL_GAME_PROGRESS.json` / `.md` reports 2,388 functions, 1,632 verified functions, 319,600 verified total-code bytes, 299,184 verified game-specific bytes (38.77%), 105 unverified candidates (29,524 bytes), and 296 assembly fallbacks (410,996 bytes). Verified coverage did not change.

No candidate verifier, compiler, or original-source build was run. Only inventory bookkeeping was refreshed. These drafts do not establish matching decompilation or gameplay correctness.

## Next work

Continue with the remaining arena/environment assembly fallbacks, prioritizing routines whose structure and data flow can be read directly from assembly. Keep all drafts marked unverified and do not run candidate verification or builds unless requested.
