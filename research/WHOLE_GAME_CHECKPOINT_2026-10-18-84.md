# Whole-game decompilation checkpoint — audio opcode 5 restore preamble

## Recovery increment

Added `AudioReaderRestorePreamblePath` for the local opcode-5 restore entry at
`0x8007DCB4`. It reads `reader+0x6CC`; mode 3 writes `0x1000` to MMIO
`0xCC003000`. It then clears `reader+0x6BC` and calls `func_8007DECC` and
`func_8007DF10` in order.

`tools/verify_audio_reader_restore_preamble.py` passes five paired pristine-DOL
cases for modes 0, 2, 3, 4, and `0xFFFFFFFF`. It compares the MMIO write,
helper-call order, reader state, stack, and r31. The helpers are paired call
sinks. Execution stops at `0x8007DCDC`, before saved CR/LR/GPR restoration and
RFI. This is path-only evidence with no function or byte credit; the enclosing
`func_8007D2FC` remains assembly-backed.

## Verification and whole-game status

- All seven affected audio reports pass: unsupported mode 512; supported
  setup 108; command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4
  ARAM/cache/failure 176; opcode 6 double-submit 9; stream helpers 378. The
  new opcode-5 preamble report passes 5 cases.
- `tools/build_original.py` succeeds with 115 modules and emits a relocatable
  object, not a matching DOL. No whole-game boot/play run was performed.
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
- Added `tools/verify_audio_reader_restore_preamble.py` and its report at
  `build/research/audio-reader-restore-preamble-verification.json`.
- Modified `tools/build_full_game_inventory.py`,
  `research/audio_command_parser_map.md`, and `NEXT_STEPS.txt`.
- Refreshed all affected audio verification reports, original-source build
  artifacts, and generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Finish opcode 5's saved-register/RFI tail and its dependency behavior, then
recover opcode 8 serialization and handlers 11, 12, and 14–19. Continue beyond
audio into gameplay, frontend, environments, runtime, and executable layout;
keep path evidence separate from complete routine recovery and matching-DOL
coverage.
