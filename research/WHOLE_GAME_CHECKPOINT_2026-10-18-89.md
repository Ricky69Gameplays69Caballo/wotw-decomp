# Whole-game decompilation checkpoint — `func_8007DECC`

## Recovery increment

Reconstructed `func_8007DECC` as a complete C routine. The 68-byte helper
restores HID2 (`0x398`), HID1 (`0x3F1`), HID0 (`0x3F0`), SPR `0x3F5`, CTR,
XER, SRR0, and SRR1 from the saved reader context at `0x801E4B20`.

`tools/verify_audio_context_spr_restore.py` passes 16 pristine-DOL comparisons
with randomized context values. The harness decodes the executed `mtspr` /
`mtctr` / `mtxer` instructions and compares all eight register writes, their
values and order, unchanged saved-context memory, stack, r31, CTR, and XER.
The function is entered directly at its DOL entry and receives whole-routine
coverage credit. Its caller and the downstream restore sequence remain
separate work.

## Verification and whole-game status

- All seven established audio reports pass: unsupported mode 512; supported
  setup 108; command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4
  ARAM/cache/failure 176; opcode 6 double-submit 9; stream helpers 378.
  Opcode-5 preamble passes 5; opcode-8 status path 3; opcode-11 records 4;
  opcode-12 nested records 4; opcode-14 stop preamble 4; `func_8007DECC`
  passes 16 whole-function cases.
- `tools/build_original.py` succeeds with 115 modules and emits a relocatable
  object, not a matching DOL. No whole-game boot/play test was performed.
- Inventory: 2,381 functions; 1,362 verified; 270,244 code bytes (32.3751%
  of 771,668 game-specific bytes); 664 assembly fallbacks / 489,876 bytes;
  355 SDK/runtime functions / 172,972 bytes. Reconciliation checks 13 inputs.
- Baseline manifest SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files in this increment

- Modified `research/audio_stream_helpers_candidates.cpp` and
  `research/audio_stream_helpers_candidates.ld`.
- Added `tools/verify_audio_context_spr_restore.py` and report
  `build/research/audio-context-spr-restore-verification.json`.
- Modified `tools/build_full_game_inventory.py` and
  `research/audio_command_parser_map.md`.
- Refreshed affected audio reports, original-source build artifacts and
  generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover `func_8007DF10`, which restores the floating-point and paired-single
state and branches according to HID2, then complete the saved CR/LR/GPR and
RFI tail in the opcode-5 path. Continue with audio handlers 15–19 and broader
gameplay, frontend, environment, runtime, and executable-layout recovery.
