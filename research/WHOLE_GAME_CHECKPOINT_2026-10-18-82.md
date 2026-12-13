# Whole-game decompilation checkpoint — audio command dispatch errors

## Recovery increment

Extended the bounded path at `0x8007D560` into `AudioReaderCommandReadDispatchPath`.
The candidate now covers all five empty table handlers (opcodes 0, 7, 9, 10,
13), nonzero command-read callback status, and invalid opcode diagnostics. It
models the observed split: on a zero diagnostic flag, errors call `OSReport`
with the original message pointer; on a nonzero flag, they call
`func_8007DE68`. Successful reads decrement the raw count by the `0x8008`-clamped
count before dispatch; nonzero read status reports without that decrement.

The expanded verifier passes 50 paired pristine-DOL cases. It checks callback
and diagnostic call order/arguments, the full reader state, dispatch flag, stack,
and r31. Read and diagnostic services are paired doubles. This does not recover
the live callback implementation, loop continuation after the dispatch join,
message output side effects, or any full parser handler. It is path-only and
adds zero function or byte coverage; `func_8007D2FC` remains a 2,112-byte
assembly fallback.

## Verification and whole-game status

- Fresh parser dispatch report: `build/research/audio-reader-command-dispatch-path-verification.json`
  (50 cases; binds DOL, sources, verifier, harness, ELF, and configuration).
- All affected audio suites pass after the shared candidate change: unsupported
  mode 512; mode-2/3 setup 108; command dispatch/error 50; opcode-1/2 payload
  handlers 224; opcode-3/4 ARAM/cache/failure 176; stream helpers 378.
- `tools/build_original.py` succeeds with 115 source modules and emits a
  relocatable object. No matching DOL or whole-game boot/play validation.
- Inventory: 2,381 functions; 1,361 verified; 270,176 code bytes (32.3663% of
  the 771,668-byte game-specific denominator); 665 assembly fallbacks / 489,944
  bytes; 355 SDK/runtime functions / 172,972 bytes.
- Reconciliation checks 13 inputs. Original DOL SHA-1 remains
  `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.
- `BASELINE_MANIFEST.json` SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Changed files in this increment

- Modified `research/audio_stream_helpers_candidates.cpp` and
  `research/audio_stream_helpers_candidates.ld`.
- Modified `tools/verify_audio_reader_empty_opcode_path.py` and
  `tools/build_full_game_inventory.py`.
- Updated `research/audio_command_parser_map.md`, `NEXT_STEPS.txt`,
  `WORKSPACE_STATUS.txt`, and the generated whole-game/merged progress JSON and
  Markdown reports.
- Added this checkpoint. The new hash-bound report and rebuilt original-source
  artifacts are under `build/`.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover the real command-read callback and the command header producer/consumer
contract. Then tackle remaining parser handlers 5, 6, 8, 11, 12, and 14–19,
including the DSP and hardware paths. Continue renderer counted subobjects and
shadows, `func_80031FBC`, collision/movement, and the rest of gameplay, frontend,
runtime, data-layout, and matching-DOL scope.
