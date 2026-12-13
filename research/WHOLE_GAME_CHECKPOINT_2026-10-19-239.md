# Whole-game checkpoint 239 — renderer resource slot allocator

Recovered and integrated `func_800C4FBC` (332 bytes), the renderer resource slot allocator called by `func_800C316C` when its 64 registry slots are full. It chooses the last record whose active flag is nonzero, unsigned priority is strictly greater than the current threshold (initially 1), state is zero, and resource pointer is null. It probes only renderer-table offset zero for a matching slot identity, then calls the release helpers and optionally stores the released handle.

The pristine-DOL differential verifier passed 133 cases, including no eligible slot, all 64 candidate indices, randomized pairs, unsigned priority extremes, ties, disqualified records, null/non-null output pointers, and identity hit/miss fixtures. It compared selected index and output value, helper calls and arguments, registry and renderer-table memory, ABI-preserved GPR/FPR state, preserved CR fields, stack, and return address. `func_800C4E58`, `func_800C4CF0`, and `func_800C6C00` were intercepted at their call boundaries; the latter two have separate C verification, while `func_800C4E58` remains a clear dependency and is next to recover.

The initial verifier comparison caught an incorrect scan in the first C draft. The DOL increments the table offset once and leaves the identity-probe path; it does not scan the full table. The final candidate reproduces that single offset-zero test and passes the expanded suite.

The original-source relocatable build passed with the candidate integrated. Inventory refresh and 13-input reconciliation passed. Inventory: 1,457/2,385 catalogued functions verified; 286,540 total verified bytes including 20,416 SDK/runtime bytes; 266,124/771,668 game-specific code bytes (34.4869%); 573 assembly fallbacks (473,580 bytes); 355 SDK/runtime routines (172,972 bytes). This remains a nonmatching relocatable object, with no boot/play validation. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. The whole-game objective remains in progress.

## Evidence hashes

- `research/func_800C4FBC_candidates.cpp`: `616cdf01183464b73ed9e1d5c05ad06bbb68410fdf7d677a4c8799be2a4f7b37`
- `research/func_800C4FBC_candidates.ld`: `e5333c57c43be2584dabb7d7ce77f85182f35a290f046b6848868ae3eaf722aa`
- `tools/verify_func_800C4FBC.py`: `9955ca96ddede95fde83203cf260fdc86b214dded1c7085e078d7cc54ca5ef2e`
- `tools/build_original.py`: `d2ed64ce0030ef8104dfd72fc76fd07796d887cdc312df62e81422bd9dbb3bee`
- `tools/build_full_game_inventory.py`: `e42e2ad89040fc7c383fd0a72c5b827a29ed9b48a45e37821422fab41047567b`
- `build/research/func-800C4FBC-verification.json`: `37af8018853c79c638ec676964be307d5b2dc45c232a22c9bf446a398f616601`
- `build/original-build/original_recovered_all.o`: `5c03464c6882391283218c28a5536dd8826bb86448c6c412907f445520735619`
- `build/original-build/original_build_manifest.json`: `7b15ef7edf14fa160ad236862f60a2ae5fe88828d2d0fc578d1d59fecd2902ac`
- `research/FULL_GAME_PROGRESS.json`: `3f3fc7d43b2e95ea72c9747f66ce12104cc62cb2abae2ebd8e252bfce15c2bc5`
- `research/MERGED_DECOMP_PROGRESS.json`: `428ade353fe96b071b00807615d0701bcd60143da5d42484041348adcfe7438f`
- `BASELINE_MANIFEST.json`: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` (unchanged)
- `baserom.dol` SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`; SHA-1 matches expected GTJE5L revision 0.

## Checkpoint file list

Changed or created: `research/func_800C4FBC_candidates.cpp`, `research/func_800C4FBC_candidates.ld`, `tools/verify_func_800C4FBC.py`, `tools/build_original.py`, `tools/build_full_game_inventory.py`, `build/research/func-800C4FBC-verification.json`, build outputs and manifest under `build/original-build/`, refreshed whole-game and merged inventory reports, `research/WHOLE_GAME_CHECKPOINT_2026-10-19-239.md`, `NEXT_STEPS.txt`, and `WORKSPACE_STATUS.txt`. `BASELINE_MANIFEST.json` was preserved unchanged. This repository has no Git metadata, so a Git diff is unavailable; this list records the checkpoint delta.

## Next work

Recover `func_800C4E58` so the allocator can be verified with its actual release logic composed. Then continue through the resource-format branches in `func_800C316C` and a complete event-resource path from `func_800BD8D0`, while maintaining the broader whole-game and original-build objective.
