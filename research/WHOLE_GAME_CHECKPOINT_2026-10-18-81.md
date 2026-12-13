# Whole-game decompilation checkpoint — audio ARAM and copy-failure paths

## Recovery increment

Expanded the bounded opcode 3/4 paths of `func_8007D2FC` with explicitly mapped
ARAM-window fixtures. Opcode 3 now has destination copies tested in that range;
opcode 4 covers ARAM sources both with its skip-copy flag clear and with the flag
set. Added controlled opcode-4 copy-failure cases and verified the documented
`0xAA` staging fill and submit behavior.

The candidate now routes the copy result through `audio_copy_payload_abi` in a
separate translation unit. Keeping the wrapper out of the caller's translation
unit preserves the observable failure return branch under the available
optimizer; a verifier-only paired dependency double forces that return to zero.
The test does not claim to reproduce the hardware exception that triggers the
failure on-console.

## Verification and build

The source-bound DOL suites all pass after the shared candidate source change:

| Verifier | Cases | Evidence |
| --- | ---: | --- |
| Unsupported mode | 512 | `build/research/audio-reader-unsupported-mode-path-verification.json` |
| Mode 2/3 setup | 108 | `build/research/audio-reader-supported-mode-setup-verification.json` |
| Empty opcode dispatch | 30 | `build/research/audio-reader-empty-opcode-path-verification.json` |
| Opcode 1/2 payload handlers | 224 | `build/research/audio-reader-payload-handlers-verification.json` |
| Opcode 3/4 mapped RAM, ARAM window, and forced failure | 176 | `build/research/audio-reader-aram-cache-paths-verification.json` |
| Audio stream helper routines | 378 | `build/research/audio-stream-helpers-verification.json` |

The new path report binds the DOL SHA-1, candidate C++ and linker inputs, the
separate copy adapter source, verifier, harness, ELF and configuration hashes.
The report remains path-only and grants zero function/byte inventory credit.
`func_8007D2FC` remains a 2,112-byte assembly fallback; command-read callback
contract, hardware exception triggering, the command error/status transitions,
and handlers 5/6/8/11/12/14–19 remain open.

`tools/build_original.py` succeeds with 115 source modules, producing a
relocatable object. `tools/build_full_game_inventory.py` reports 2,381 routines,
1,361 verified, 270,176 verified code bytes (32.3663% of the 771,668-byte
game-specific denominator), 665 assembly fallbacks (489,944 bytes), and 355
SDK/runtime routines (172,972 bytes). Reconciliation checks 13 inputs. This is
not a matching DOL; no whole-game boot/play verification was performed. Original
DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files in this increment

- Added `research/audio_copy_adapter_candidates.cpp` and this checkpoint.
- Modified `research/audio_stream_helpers_candidates.cpp`,
  `tools/build_original.py`, the six `tools/verify_audio_reader_*.py` /
  `tools/verify_audio_stream_helpers.py` audio verifiers, and
  `tools/build_full_game_inventory.py`.
- Updated `research/audio_command_parser_map.md`, `NEXT_STEPS.txt`,
  `WORKSPACE_STATUS.txt`, `research/FULL_GAME_PROGRESS.json/.md`, and
  `research/MERGED_DECOMP_PROGRESS.json/.md`.
- Generated original-source build artifacts and six refreshed audio verification
  reports under `build/`.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`. The baseline manifest
  SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Next whole-game work

Continue with the parser's command-read callback and cursor state around
`0x8007D560`, then command error/status handling and remaining table entries.
Keep CEnvironment counted subobjects/shadow behavior, `func_80031FBC`, terrain
collision/movement, and cross-subsystem gameplay recovery in the backlog.
Maintain the distinction between readable behavioral recovery and matching-DOL
work.
