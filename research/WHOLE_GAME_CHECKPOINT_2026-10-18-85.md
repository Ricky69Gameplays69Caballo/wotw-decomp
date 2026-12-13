# Whole-game decompilation checkpoint — audio opcode 8 status path

## Recovery increment

Added `AudioReaderOpcode8StatusPath` for handler entry `0x8007D8D4`. It copies
`reader+0x6BC` to the four-byte payload at `reader+0x708`, serializes
`reader+0x6D4` in little-endian order at `reader+0x704`, writes payload length
4 at `reader+0x702`, then submits 12 bytes from `reader+0x700`.

`tools/verify_audio_reader_opcode8_status.py` passes three pristine-DOL
differential cases with submit results 0, 1, and `0xFFFFFFFF`. The callback is
a paired sink; nonzero original results are stopped at the parser-loop entry
after comparing serialized state. This is bounded path-only evidence, not full
dispatcher or consumer recovery and grants no function or byte credit.

The prior opcode-5 restore preamble candidate also remains hash-current and
passes its five mode cases. It ends before saved-register restoration and RFI.

## Verification and whole-game status

- All seven established audio reports pass: unsupported mode 512; supported
  setup 108; command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4
  ARAM/cache/failure 176; opcode 6 double-submit 9; stream helpers 378.
  Opcode-5 preamble passes 5; opcode-8 status path passes 3.
- `tools/build_original.py` succeeds with 115 modules and produces a
  relocatable object, not a matching DOL. No whole-game boot/play test was run.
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
- Added `tools/verify_audio_reader_opcode8_status.py` and report
  `build/research/audio-reader-opcode8-status-verification.json`.
- Modified `tools/build_full_game_inventory.py`,
  `research/audio_command_parser_map.md`, and `NEXT_STEPS.txt`.
- Refreshed affected audio reports, original-source build artifacts and
  generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover opcode 11's linked-record serializer with the 64-entry traversal cap,
then opcode 12's base record and two sublist serializers. Continue audio
hardware, callbacks, and the opcode-5 context restore tail, then expand across
gameplay, frontend, environments, runtime, and executable layout. Keep path
evidence separate from complete routine recovery and matching-DOL coverage.
