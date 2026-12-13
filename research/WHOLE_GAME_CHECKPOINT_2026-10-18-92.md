# Whole-game decompilation checkpoint — audio context save helper

## Recovery increment

Added `AudioReaderFloatContextSavePath`, covering all of `func_8007EC8C`
(`0x8007EC8C` through its return at `0x8007EDB4`). Twelve pristine-DOL
comparisons cover the object flag update, FPR0–FPR31 saves, FPSCR save, HID2
gate, and paired-single context stores. Unicorn does not retain HID2 SPR
`0x398` or implement Gekko `psq_st`; the verifier supplies per-case HID2 and
models each W=0 float store as the paired FPR's raw 8-byte value. This is
complete path evidence, not a source reconstruction, and receives no routine
or byte credit.

All 16 audio verifiers pass. The original-source build succeeds for 115
modules and produces a relocatable object, not a DOL. Inventory remains
2,381 functions; 1,362 verified; 270,244 game-specific bytes (32.3751%);
664 assembly fallbacks (489,876 bytes); 355 SDK/runtime functions
(172,972 bytes). Reconciliation checks 13 inputs. No whole-game boot/play run
was performed. DOL SHA-1:
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Recover `func_8007EB64`, which restores floating-point and paired-single
context, then join verified segments and helpers into a complete
`func_8007DF10` reconstruction. Continue through the interrupt saved-register
and RFI tail, the remaining audio handlers, and broader game systems.
