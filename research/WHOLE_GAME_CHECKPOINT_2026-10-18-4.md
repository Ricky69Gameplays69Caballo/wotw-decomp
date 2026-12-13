# Whole-game decompilation checkpoint — 2026-10-18 resource I/O follow-on

## Evidence refreshed

Re-ran `tools/verify_resource_io_wrappers.py` against the pristine GTJE5L Rev 0
DOL (SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`). The current source,
verifier, linker map, and compiled ELF hashes are recorded in
`build/research/resource-io-wrappers-verification.json`. The report passes 13
function groups and 38 comparisons, covering file read/close results, memory
copy bounds/cursor movement, BAD/GDS loaders, cache/disc fallbacks, temporary
and permanent heap paths, path conversion, and projection-mode arguments.

The refreshed report restored current verification credit for 12 routines
(1,172 bytes) that were previously classified as unverified. The older 1,344
routine total had effectively carried credit for all 54 source candidates;
current hash-bound evidence now supports 1,302 total, with 42 candidates
(2,860 bytes) still unverified. This resolves the previous checkpoint's
accounting discrepancy without treating unverified source as completed work.

## Build and inventory

`tools/build_original.py` succeeds and produces the 105-module relocatable
candidate object; this is not a matching DOL.

The current whole-game inventory accounts for 2,375 routines: 1,302 verified
routines / 258,500 code bytes, including 238,084 / 771,668 game-specific bytes
(30.85%) and 20,416 / 193,388 SDK/runtime bytes; 42 unverified source
candidates / 2,860 bytes; 676 assembly fallbacks / 498,764 bytes; and 355
SDK/runtime routines / 172,972 bytes. Full readable recovery, whole-game
behavior verification, and a matching DOL remain unfinished.

## Evidence hashes

| Artifact | SHA-256 |
| --- | --- |
| `research/engine_io_candidates.cpp` | `0581348c818dac6f7fcf039766f99b80f8437da2de7588ff6b29dcdcc673002a` |
| `tools/verify_resource_io_wrappers.py` | `88f97c4226ad00e4f08dc75a42804f66386a837a57c8ccdd4e2e338d0a646585` |
| `build/research/resource_io_test_candidates.elf` | `4166e16d5cb69a88b09efa8b3159b3440a841f520a7761421ad65608f157df8f` |
| `build/research/resource-io-wrappers-verification.json` | `4e96f750e10a9cdfe5e489da8db9af1b952d69204f3b5a8d7490b4f56ce79434` |
| `build/original-build/original_recovered_all.o` | `1a7bd2c6f9d2708f1552293a8d3c2c40d01c35ee520b2aeecc516ff420bb306e` |
| `research/FULL_GAME_PROGRESS.json` | `fa36a6b648081759a3216fcd30ebf6f9c9234993a0cc252d9745ddb2d68e0a2c` |
| `BASELINE_MANIFEST.json` | `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154` |

The baseline manifest is unchanged. The primary PC port and original disc
assets remain untouched.

## Next work

Move to the bootstrap/main-loop execution path, beginning with a bounded,
high-impact portion of `APP_Process__Fv` at `0x8000D8D4` or its event/loading
callers. Preserve the full state-machine scope across follow-on turns. Continue
to verify against the pristine DOL, integrate readable source in the original
candidate build, and refresh hash-bound inventory evidence.
