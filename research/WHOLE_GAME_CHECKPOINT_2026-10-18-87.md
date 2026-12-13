# Whole-game decompilation checkpoint — audio opcode 12 nested records

## Recovery increment

Added `AudioReaderOpcode12RecordsPath` for handler `0x8007D9BC`. It walks the
global list at `0x800000DC`, capped at 64 top-level records. Each record
serializes its address and six fields at `+0x2C8..+0x2D8`, plus the word at
`+0x2F0`, followed by item pointers from the sublist at `+0x2E8` (next link
`+0x2E0`) and the sublist at `+0x2F4` (next link `+0x10`). The two sublist
counts occupy record offsets 28 and 32; all serialized words are little-endian.
The handler stores top-level count and payload length, then submits the command.

`tools/verify_audio_reader_opcode12_records.py` passes four pristine-DOL cases:
empty, one record, multiple records with populated sublists and nonzero submit
status, and the 64-record cap with an extra node. It compares submit arguments,
the full 0x10000-byte reader region, stack and r31. Submit and parser-loop
destinations are paired sinks. This is bounded path evidence with no function
or byte credit.

## Verification and whole-game status

- All seven established audio reports pass: unsupported mode 512; supported
  setup 108; command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4
  ARAM/cache/failure 176; opcode 6 double-submit 9; stream helpers 378.
  Opcode-5 preamble passes 5; opcode-8 status path 3; opcode-11 records 4;
  opcode-12 nested records 4.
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
- Added `tools/verify_audio_reader_opcode12_records.py` and report
  `build/research/audio-reader-opcode12-records-verification.json`.
- Modified `tools/build_full_game_inventory.py`,
  `research/audio_command_parser_map.md`, and `NEXT_STEPS.txt`.
- Refreshed affected audio reports, original-source build artifacts, and
  generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover the audio handlers at `0x8007DC84` and `0x8007DB00..0x8007DC80`, then
continue the opcode-5 saved-context/RFI path and real reader callbacks. Broaden
recovery across gameplay, frontend, environments, runtime, and executable
layout. Keep path comparisons separate from whole-routine recovery and
matching-DOL coverage.
