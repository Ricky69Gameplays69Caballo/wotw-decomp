# Whole-game decompilation checkpoint — audio opcode 14 stop preamble

## Recovery increment

Added `AudioReaderOpcode14StopPath` for `0x8007DC84..0x8007DCB4`. It decodes
the byte-reversed offset at `reader+0x704`, stores it at `reader+0x370`, clears
MSR bit `0x8000` (the bit excluded by the original `rlwinm` mask), writes a
zero word to `0xCC003004`, and writes a zero halfword to `0xCC002002`.

`tools/verify_audio_reader_opcode14_stop.py` passes four pristine-DOL cases
with input MSRs `0x2000`, `0x10000`, `0x18000`, and `0x8000`. It compares the
reader state, resulting MSR, ordered MMIO writes, stack and r31, stopping at
`0x8007DCB4` before the opcode-5 restore sequence. This is path-only evidence
and grants no function or byte credit. An all-ones MSR fixture raised an
emulator exception at the original `mfmsr` sequence and was excluded from the
accepted cases.

Opcode 12's nested-record serializer also passes four cases, including both
sublist types and the 64-record cap. Opcode 5, 8, and 11 paths remain passing.

## Verification and whole-game status

- All seven established audio reports pass: unsupported mode 512; supported
  setup 108; command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4
  ARAM/cache/failure 176; opcode 6 double-submit 9; stream helpers 378.
  Opcode-5 preamble passes 5; opcode-8 status path 3; opcode-11 records 4;
  opcode-12 nested records 4; opcode-14 stop preamble 4.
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
- Added `tools/verify_audio_reader_opcode14_stop.py` and report
  `build/research/audio-reader-opcode14-stop-verification.json`.
- Modified `tools/build_full_game_inventory.py`,
  `research/audio_command_parser_map.md`, and `NEXT_STEPS.txt`.
- Refreshed affected audio reports, original-source build artifacts, and
  generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Continue opcode 14 through the shared saved-register/RFI tail, then inspect
handlers 15–19 and the callback implementation. Broaden recovery beyond audio
across gameplay, frontend, environments, runtime, and executable layout; do
not treat bounded path comparisons as full routine recovery.
