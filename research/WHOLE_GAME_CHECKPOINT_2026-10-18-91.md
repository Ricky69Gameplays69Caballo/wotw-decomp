# Whole-game decompilation checkpoint — audio synchronization tail

## Recovery increment

Added `AudioReaderFloatSyncTailPath` for `func_8007DF10` from `0x8007E08C`
through its return at `0x8007E0CC`. Four pristine-DOL comparisons cover equal
and different global pointers, a null destination, and both initial states of
the object's halfword flag. They compare call order and arguments, registers,
global/object memory, and the set/restore of bit 0 at object offset `0x1A2`.
Calls to `func_8007EC8C` and `func_8007EB64` are intercepted at their entries;
their internal behavior is excluded. The path has no function or byte credit.

The earlier FPU/paired-single prefix remains a separate 12-case path report.
Its HID2 and Gekko `psq_l` emulator shims are documented in checkpoint 90.
Together the two path candidates cover the observed `func_8007DF10` body, but
the helper implementations remain separate assembly fallbacks and the paths
do not constitute a whole-function reconstruction.

All 15 audio verifiers pass. `tools/build_original.py` succeeds for 115
modules and emits a relocatable object, not a matching DOL. Inventory remains
2,381 functions; 1,362 verified; 270,244 game-specific bytes (32.3751%);
664 assembly fallbacks (489,876 bytes); 355 SDK/runtime functions
(172,972 bytes). Reconciliation checks 13 inputs. No whole-game boot/play run
was performed. Original DOL SHA-1:
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Files changed in this increment

- `research/audio_stream_helpers_candidates.cpp` and `.ld`
- `tools/verify_audio_float_sync_tail_path.py`
- `tools/build_full_game_inventory.py`
- `research/audio_command_parser_map.md` and `NEXT_STEPS.txt`
- Generated path report, inventory, merged progress, and build manifest

## Next

Recover `func_8007EC8C` and `func_8007EB64`, then combine the FPU prefix,
synchronization tail, and helpers into a complete `func_8007DF10` candidate.
Continue through the saved-register/RFI tail, audio handlers 15–19, and the
actual callback contract before broadening to additional game subsystems.
