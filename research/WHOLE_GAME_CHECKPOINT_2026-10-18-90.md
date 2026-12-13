# Whole-game decompilation checkpoint — audio FPU restore prefix

## Recovery increment

Added `AudioReaderFloatRestorePath` for the prefix of `func_8007DF10` from
`0x8007DF10` through the 32nd scalar FPR load at `0x8007E088`. The path sets
the MSR for floating-point access, restores FPSCR, conditionally restores
paired-single state and GQR registers according to HID2, then loads FPR0–FPR31
from the saved context.

`tools/verify_audio_float_restore_path.py` passes 12 pristine-DOL comparisons
with four HID2 values and three safe MSR inputs. It compares reader memory
reads, GQR writes, FPR/FPSCR/MSR/CR/CTR/XER, LR, stack, r31, and unchanged
context through the stop point. Unicorn does not retain Gekko HID2 SPR `0x398`
or implement `psq_l`; the verifier supplies HID2 from the saved context and
models each `psq_l` as its W=0 eight-byte read, then skips the unsupported
instruction. The intermediate paired-single FPR values are overwritten by the
subsequent 32 `lfd` instructions. This report is path-only and gives no
function or byte credit. The global synchronization/callback tail remains
uncovered.

`func_8007DECC` remains a complete verified 68-byte C routine. Its 16-case
report remains source-current.

## Verification and whole-game status

- All 14 audio verifiers pass: unsupported mode 512; supported setup 108;
  command dispatch/errors 50; opcode 1/2 payload 224; opcode 3/4 ARAM/cache/
  failure 176; opcode 6 double-submit 9; stream helpers 378; opcode-5 preamble
  5; opcode-8 status 3; opcode-11 records 4; opcode-12 nested records 4;
  opcode-14 stop preamble 4; `func_8007DECC` 16; FPU restore prefix 12.
- `tools/build_original.py` succeeds with 115 modules and produces a
  relocatable object, not a matching DOL. No whole-game boot/play run was done.
- Inventory remains 2,381 functions; 1,362 verified; 270,244 code bytes
  (32.3751% of 771,668 game-specific bytes); 664 assembly fallbacks / 489,876
  bytes; 355 SDK/runtime functions / 172,972 bytes. Reconciliation checks 13
  inputs.
- Baseline manifest SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.
- DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed files in this increment

- Modified `research/audio_stream_helpers_candidates.cpp` and
  `research/audio_stream_helpers_candidates.ld`.
- Added `tools/verify_audio_float_restore_path.py` and report
  `build/research/audio-float-restore-path-verification.json`.
- Modified `tools/build_full_game_inventory.py`,
  `research/audio_command_parser_map.md`, and `NEXT_STEPS.txt`.
- Refreshed all affected audio reports, original-source build artifacts and
  generated full/merged progress summaries.
- Preserved `baserom.dol` and `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover the full `func_8007DF10` global synchronization/callback tail, then
continue through the opcode-5 saved CR/LR/GPR restore and RFI. Recover audio
handlers 15–19 and the true reader callbacks, then broaden beyond audio across
gameplay, frontend, environments, runtime, and executable layout. Keep the
emulator shims and path-only comparisons separate from whole-function
recovery.
