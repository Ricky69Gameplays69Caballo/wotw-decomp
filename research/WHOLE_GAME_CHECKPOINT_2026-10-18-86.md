# Whole-game decompilation checkpoint — audio opcode 11 linked records

## Recovery increment

Added `AudioReaderOpcode11RecordPath` for handler `0x8007D91C`. It walks the
list rooted at `0x800030C8`, capped at 64 records. Each record contributes its
address and the words at `+0`, `+0x14`, and `+0x18`, serialized as four
little-endian words; the next record pointer is at `+4`. It writes the top-level
count at `reader+0x708`, the payload length with the original 32-bit
byte-reversed store at `reader+0x702`, then submits header and payload.

`tools/verify_audio_reader_opcode11_records.py` passes four pristine-DOL cases:
empty input, one record, multiple records with a nonzero callback return, and
the 64-record cap with a 65th node present. It compares the submit arguments,
serialized bytes, full 0x10000-byte reader region, stack, and r31. The submit
callback and nonzero parser-loop destination are paired sinks. This is bounded
path evidence and grants no function or byte credit.

The opcode-5 preamble and opcode-8 status serializers remain verified at five
and three cases respectively. All retain path-only scope.

## Verification and whole-game status

- All seven established audio reports pass: unsupported mode 512; supported
  setup 108; command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4
  ARAM/cache/failure 176; opcode 6 double-submit 9; stream helpers 378.
  Opcode-5 preamble passes 5; opcode-8 status path passes 3; opcode-11 record
  path passes 4.
- `tools/build_original.py` succeeds with 115 modules and emits a relocatable
  object, not a matching DOL. No whole-game boot/play test was performed.
- Inventory remains 2,381 functions; 1,361 verified; 270,176 code bytes
  (32.3663% of 771,668 game-specific bytes); 665 assembly fallbacks / 489,944
  bytes; 355 SDK/runtime functions / 172,972 bytes. Reconciliation checks 13
  inputs.
- Baseline manifest SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files in this increment

- Modified `research/audio_stream_helpers_candidates.cpp` and
  `research/audio_stream_helpers_candidates.ld`.
- Added `tools/verify_audio_reader_opcode11_records.py` and report
  `build/research/audio-reader-opcode11-records-verification.json`.
- Modified `tools/build_full_game_inventory.py`,
  `research/audio_command_parser_map.md`, and `NEXT_STEPS.txt`.
- Refreshed affected audio reports, original-source build artifacts and
  generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover opcode 12's serializer rooted at `0x800000DC`, including its two
linked sublists and 64-record traversal cap. Then continue the opcode-5
context tail, remaining audio DSP and callback behavior, and broader gameplay,
frontend, environment, runtime, and executable layout recovery. Keep path
evidence distinct from whole-routine recovery and matching-DOL coverage.
