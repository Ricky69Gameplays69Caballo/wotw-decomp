# Whole-game decompilation checkpoint — 2026-10-18 FilterInvalidInputs mask paths

## Verified path recovery

Recovered readable C++ for `FilterInvalidInputs__11CPlayerAnimUl` from `0x800385B0` through `0x800388EC` (828 bytes) in `research/player_input_candidates.cpp`. The branch-specific masks differ for modes 0/7, 1, 2, 3, 4 and 99. Modes 2 and 3 converge through distinct assembly labels; correcting that distinction resolved the differential mismatch.

`tools/verify_player_input_mode_state_mask_path.py` passes 9,216 pristine-DOL cases across all 256 state IDs, nine owner modes and four owner/character/proximity/gate fixtures. It compares both returned input words and the animation flag word modified by table-gated edges. The report is hash-bound to DOL SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`, source, linker script, verifier and compiled candidate ELF. The inventory now lists this as a verified path segment only; it receives no function-count or byte-coverage credit.

After final source cleanup and branch edits, the prior three contiguous path verifiers were also rerun: 4,096 cases at `0x80038258-0x8003831C`, 60 cases at `0x8003831C-0x800383BC`, and 4,096 cases at `0x800383BC-0x800385B0`. All pass and their reports were refreshed against the same source hash.

## Build and coverage

The original-source relocatable build succeeds with 111 source modules, and the inventory/reconciliation succeed. Whole-function coverage remains 2,379 routines, 1,350 verified / 264,244 code bytes, including 243,828 game-specific bytes (31.60% of 771,668); 2 unverified source candidates / 1,860 bytes; 672 assembly fallbacks / 494,016 bytes; and 355 SDK/runtime routines / 172,972 bytes. The relocatable build is not a matching DOL. `BASELINE_MANIFEST.json` and proprietary assets are unchanged.

## Next work

Continue `FilterInvalidInputs` after `0x800388EC` through its 2,996-byte function end at `0x80038DF0`, covering grabability dependencies, animation-state masks, and the final high/low word stores. Then proceed across player movement/combat and battle lifecycle, alongside broader arena/event, frontend, audio/runtime, and original DOL layout/build recovery. Full-game recovery remains incomplete.
