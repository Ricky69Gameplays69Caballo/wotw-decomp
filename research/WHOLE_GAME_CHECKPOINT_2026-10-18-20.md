# Whole-game decompilation checkpoint - 2026-10-18 APP_Process state-0 readiness prefix

## Controller and frontend polling

Added `APP_ProcessState0Readiness__Fv` in `research/app_process_candidates.cpp`, covering the top-level state-0 path from controller reset/polling through the asynchronous frontend readiness query at `0x8000DA10`. It preserves the controller sample byte at `0x800FCC8D`, performs the callback through the original vtable slot with the DOL this adjustment, and returns the readiness result. The subsequent state transition branch and its larger loading path remain outside this candidate.

`tools/verify_app_process_state0_readiness.py` passes 24 original-DOL differential cases: two frame-mask settings, four controller return values, and three readiness values including both not-ready and ready. It compares call order and arguments, virtual-call this pointer, readiness result, globals and stack boundary. Controller and readiness callees are controlled stubs; their internals are not claimed as recovered.

The inventory now tracks ten APP_Process path slices without function or byte-coverage credit. The nine other path verifiers were rerun on the final candidate source and passed. The original-source object rebuilt successfully and reconciliation passed. It is a relocatable object, not a matching DOL. Whole-function progress is still 2,375 routines total, 1,342 verified / 263,236 code bytes, 242,820 / 771,668 game-specific bytes (31.47%), with 673 assembly fallbacks. The binary-match axis and whole-game readable-source axis remain unfinished.

Evidence hashes:

- State-0 readiness report: `1a1ee948fa8681f438c78c5ba84815ddd196937cf3b8417a5a9ab42913a16464`
- State-0 readiness verifier: `fbb1c75775849fd4ac20e0e17a496bcfdec46341c4ea4da104fe998bdb59f8d4`
- Candidate source: `6183d7d283e40d47b65e350037ab02bbec9781dd43c773fdeea997f10a693c70`
- Inventory builder: `b0f282cfcdff0050e6bfa35808cabfbba55c5df395978d51639f58ad7f40ee95`
- Candidate PPC object: `608c0874e08c9a14827b079d69f46b3f333be009f1352ed1211b423798813cff`
- Original-source aggregate object: `563c3df01d0a7bfbaded92609fdbd700b2cc27d374196de9eb9dc65c6a678d3c`
- Full progress JSON: `bb62a45472d715744f481223bcd154237ea679484329bb8f100cb21ea79f89d2`
- Full progress Markdown: `5ef5b2167cdefbb1ddc9f3d53c5df865c973c17bfe598cb107e5a78ede0f1b4d`
- Reconciled progress JSON: `5f73c729f70efc867e6c3e94bbe0d6ca1b7999de439099c8e91a53580aefab4b`
- Reconciled progress Markdown: `d215dba2a94be9091c07261c69e818a978036c5d0c06c81c1c90290f0faaddcb`
- Baseline manifest remains unchanged: `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`

## Next work

Cover the state-0 readiness branch after `0x8000DA10`, then continue the other top-level application states and uncovered whole-game systems. Keep path coverage separate from complete-function recovery and continue both assignment axes.
