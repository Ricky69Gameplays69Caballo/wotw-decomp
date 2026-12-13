# Whole-game decompilation checkpoint — 2026-10-18 APP_Process state 1

## State-1 frontend readiness transition

Added readable C++ for `APP_Process__Fv` state 1 (`0x8000DAF4`–`0x8000DB4C`,
88 bytes). It polls the frontend loader with the original two-call order. A false
readiness result leaves the application state and match selection untouched; a
true result advances both state bytes to 2 and resets the frontend stage fields
to 0 and 6 before reaching the common frame tail.

`tools/verify_app_process_state1.py` passes 12 DOL-versus-compiled PPC cases,
covering both readiness outcomes, pause masks that do and do not suppress the
frame counter, and several prior state bytes. It compares calls/arguments and
return value, all `0x2D900` game-global bytes, `0x500` match bytes, application
state and stack boundary. Loader routines are return-only hooks; their internal
behavior is outside the readiness-transition claim.

The original-source bundle was rebuilt successfully with 109 source modules /
110 object artifacts. `original_recovered_all.o` is 1,608,688 bytes (SHA-256
`a500a0d06c15623c4df0fa8a9454eb2d7ed3e1f79875199725e3468f3232e37b`), a
relocatable nonmatching object. Progress inventory now tracks five verified
APP_Process path segments separately and grants none function-count or byte
coverage credit. Totals remain 2,375 routines, 1,342 verified routines /
263,236 code bytes, 242,820 / 771,668 game-specific bytes (31.47%), and 673
assembly fallbacks. APP_Process remains assembly at whole-function level.

Current evidence hashes:

- State 1 report: `b58236752736d81fb7b5ffe6911b3305f10d14cf10d481d3092286a0138ca31b`
- State 8 report: `10dc6f8112cdc2d0a77d4b0a632bd4b604704565f857592b23b0be77c17c1dc0`
- State 7 report: `bf541da44852b6e7707bd92ce3bf90a1c70ce226463aef52965f5f99f2f4defc`
- State 6 report: `e264750b7664d8c0932130204f644f65e3e78c655256b4c644f3b889e3b4892b`
- Prefix report: `e2834e430065cd6cfcdf0fb319ab8eff75352ef9aaa4514d9974cf3c347ea322`
- Candidate source: `dfb002969e9c437732b8b3e9111399722fc8cc567e65eb3df7df3378366cf0f5`
- Progress JSON: `b7e4ed2a29dcc1aa8f3a6131d902d3a3b4b63dd3fafd17016e18ab64e324ca49`
- Progress Markdown: `3fa0695513e1bef11a40313a586a62eb7a7e5cda5801bab1e955aa3a1208d3cc`
- Baseline manifest unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

Files changed since baseline for this increment:

- `research/app_process_candidates.cpp`
- `tools/verify_app_process_state1.py`
- `tools/build_full_game_inventory.py`
- refreshed reports/ELFs for state 1, state 6, state 7, state 8 and the prefix
- `build/research/app_process_candidates.o`
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json/.md`, `research/MERGED_DECOMP_PROGRESS.json/.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint

The checkout has no Git metadata; this path list records the increment instead
of a Git diff. The baseline manifest itself is unchanged.

## Next work

Recover state 2's frontend data-loading stages and branch outcomes, then state
0/3/4/5 as feasible. The full state machine and whole-game objective remain
unfinished; keep advancing through other executable systems after this path.
