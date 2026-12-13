# Whole-game decompilation checkpoint — 2026-10-18 Beach renderer candidate

## Beach renderer recovery

Recovered `func_80069318` (DOL `0x80069318`, 980 bytes) as a readable C++ candidate in `research/beach_event_candidates.cpp`. The assembly function body was replaced with an explicit source-candidate marker, so the original-source bundle compiles the candidate and the inventory no longer counts this span as an assembly fallback. It remains **reconstructed but unverified** for inventory purposes: `tools/verify_beach_renderer.py` passes 42 differential scenarios (six event states × seven two-player status patterns), comparing the event object, geometry array, game fixture, renderer matrix table, dependency order and arguments, and stack. Renderer and character backend routines are identically intercepted and logged, so their internal behavior is outside this report's scope. The report is `build/research/beach-renderer-verification.json`.

The differential work caught and fixed three translation errors: an extra `0x2720` write on status 1/3, the fourth float passed to the first directional light, and the matrix pointer store/argument at `self+0x2048`.

## Fresh validation and inventory

All Beach reports were regenerated after the source/assembly changes:
- `verify_beach_event_curve.py`: 2,580 cases passed.
- `verify_beach_token_installer.py`: 84 cases passed.
- `verify_beach_state.py`: 19 partial differential cases passed; this remains unverified because character helper bodies and shared per-frame effectors are intercepted.
- `verify_beach_event_helper.py`: 2,048 cases passed.
- `verify_beach_renderer.py`: 42 partial differential scenarios passed with backend dependency doubles as described above.

`tools/build_original.py` succeeds with 110 source modules and emits `build/original-build/original_recovered_all.o`; this is a relocatable candidate bundle, not a matching DOL. `tools/build_full_game_inventory.py` and `tools/reconcile_decomp_progress.py` both complete successfully. Current inventory: 2,379 routines; 1,350 verified / 264,244 total code bytes, including 243,828 game-specific bytes (31.60% of the 771,668-byte game-specific denominator); two source-only candidates / 1,860 bytes; 672 assembly fallbacks / 494,016 bytes; 355 SDK/runtime routines / 172,972 bytes. The 980-byte renderer candidate does not add verification credit.

The original DOL SHA-1 remains the expected `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. `BASELINE_MANIFEST.json` SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`. Configured tools report Zig 0.15.2 and AMD LLD 23.0.0.

## Evidence hashes

- DOL SHA-256: `93067230ad68901dd41f56752dc431d6c6904f75cd85d754eeea619f982adc14`
- Candidate source SHA-256: `d5aa0d1a5a926006e4308e9375f06813f053087ec0cf0555b1e20b7165580e13`
- Beach assembly SHA-256: `b64611fd21e75d341ae6edeffe2636fd8ca424a4f7cc588bad37ef5cb4dbe29d`
- Inventory builder SHA-256: `8591b80852cb135fe36c950015c728a08a365ff0336e042aa41d160ccfed62f4`
- Renderer verifier SHA-256: `0658a73e292f9cb8f6d8f641b23519c785cb73bdf29cde07b599120f5db46e34`
- Renderer report SHA-256: `315314ee792fca2d03d806ec0028e923f2bdcee0c8d51ae823ed3e7ab90a5a56`
- Renderer candidate ELF SHA-256: `90112b77862c150f165ff08f92d7260bbdb0262e79cf08952d21ccce411ae0e3`
- Relocatable object SHA-256: `a604a809811b0fc478dd0dbc80fa6595764e74c22144c312fcc3f060f636f2c4`
- Build manifest SHA-256: `093e812d864ab7ff69bfc8eee8623f3f4c1ca9dab2a1841e04274741e9b65928`
- Full progress JSON SHA-256: `c386c68a159dad1dd2a508b3cd9de1ed7acc67d12ce0c7406f5cab9d7786a243`
- Reconciled progress JSON SHA-256: `8be96844ae7999a94860b016c9b2e075951cee0da205de8e25a630fcceda73a8`
- Baseline manifest SHA-256: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Changed files in this increment

`research/beach_event_candidates.cpp`, `asm/SpecialEvents/SE_Beach.s`, `tools/build_full_game_inventory.py`, `build/research/beach-event-curve-verification.json`, `build/research/beach-token-installer-verification.json`, `build/research/beach-state-verification.json`, `build/research/beach-event-helper-verification.json`, `build/research/beach-renderer-verification.json`, `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, `research/MERGED_DECOMP_PROGRESS.md`, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No original assets were modified. The repository has no Git metadata; the original baseline manifest remains preserved and unchanged.

## Next work

Continue across the executable rather than spending the next increment only on Beach. Start a player-control/combat target with `FilterInvalidInputs__11CPlayerAnimUl` (DOL `0x8003823C`, 2,996 bytes): establish its ABI, caller data flow and external dependencies, then recover and verify a bounded logical segment or the complete routine. Keep the complete routine in the backlog, along with `func_80068FA8` state-2 helper verification, broad player/combat and battle lifecycle recovery, frontend/audio/runtime, and whole-DOL data/build matching. Overall whole-game recovery remains unfinished.
