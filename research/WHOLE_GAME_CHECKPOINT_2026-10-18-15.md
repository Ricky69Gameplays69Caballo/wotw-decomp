# Whole-game decompilation checkpoint — 2026-10-18 APP_Process state 2 stages

## Frontend data-loading stages 2 and 4

Added readable C++ for the `APP_Process__Fv` state-2 frontend branches at stages
2 and 4, including the common stage increment at `0x8000EAA8`. Stage 2 calls
`LoadData(frontend, 0)`. Stage 4 calls `LoadData(frontend, 2)`, initializes the
frontend with application-state byte 4 and `lbl_800FCC8D`, enables analog to
digital controller copying, and then advances the stage byte.

`tools/verify_app_process_state2_stages.py` passes 36 DOL-versus-compiled PPC
cases. The matrix varies stage 2/4, frame-counter gate, selection byte,
`lbl_800FCC8D`, and state memory. It compares service order/arguments,
`0x2D900` game-global bytes, `0x500` frontend bytes, application state, and
stack boundary. The initial stage-4 comparison exposed a wrong source for the
initializer's first byte; disassembly showed it reads application-state byte 4,
which is now fixed and covered by the passing suite. Loader, frontend and
controller service bodies are return-only hooks and remain outside this branch
claim. Stages 0, 1, 3, 5, and other transitions remain unverified.

Because the shared candidate source changed, the prefix, state-1, state-6,
state-7, and state-8 reports were recompiled and rerun; all pass. The original
source bundle builds with 109 modules / 110 artifacts. `original_recovered_all.o`
is 1,610,800 bytes (SHA-256
`16b895ea2d4a736df103ff6e432282f597cfdffeea48983ab48c0eda6907a7c1`), a
relocatable nonmatching object.

The progress inventory tracks six APP_Process path slices with hash-bound
reports and zero function-count/byte-coverage credit. The full routine remains
an assembly fallback. Whole-game totals remain 2,375 routines, 1,342 verified
routines / 263,236 code bytes, 242,820 / 771,668 game-specific code bytes
(31.47%), and 673 assembly fallbacks. Whole-game recovery and matching DOL
remain unfinished.

Evidence hashes:

- State-2 stages report: `b7b47977d450f62b97bc0dd201ae660e6311f8743ea8b18a608e9e0ff62eae27`
- State-1 report: `939718522aa09e05a913bfed11855543f287e4a364fe5a281d6124dc26916f9a`
- State-8 report: `3208c4ee16b0bf98a2a8a50a850ddaa27571b7563f122cb28b0b6e8e77f659f8`
- State-7 report: `dbac1f8cac7ab1ea50f5738f1a24efb4c6e81cb7c63ea885df965dc968ddef8f`
- State-6 report: `63a14a20c2146115c76dae1eebdc756fd47c789faa22c4ae15624602ce737be0`
- Prefix report: `916379055c0aade8a17476c124ccd79a59c80b898eea28c16a74cb63bc2bc0fc`
- Candidate source: `c25319ec5c4d8041b49ff714ad06a89a6f98037dc46d8680c3d9cb421943d3ef`
- Progress JSON: `95e99d296fb060a58bfeeb7f894cdb8729709f5e72e3b1accd843651ad5201e8`
- Progress Markdown: `aa5ae19373a45ecab6fe155e2dec945b716ff38ad94ea9290ce511850e672471`
- `BASELINE_MANIFEST.json` unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Files changed since baseline in this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state2_stages.py`
- `tools/build_full_game_inventory.py`
- refreshed verification reports and ELFs for the prefix and states 1, 6, 7, and 8
- `build/research/app_process_state2_stages.elf`, `.ld`, and verification JSON
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

No Git metadata is present in the checkout; this changed-path list replaces a
Git diff. The baseline manifest remains unchanged.

## Next work

Continue the remaining state-2 stage branches (especially stage 0/reset,
stage 1, stage 3 match setup, and stage 5 audio/frontend startup), then state 0,
3, 4, and 5 at the top-level dispatcher. After `APP_Process`, continue across
the remaining whole-game execution paths; the objective remains in progress.
