# Whole-game decompilation checkpoint — audio context helpers

## Recovery increment

Added a complete-body candidate for `func_8007EB64` (`0x8007EB64–0x8007EC88`).
Sixteen pristine-DOL cases cover its object flag gate, FPSCR restore, HID2
paired-load path, all scalar FPR restores, memory reads, and final state.
Unicorn HID2 and Gekko `psq_l` shims are used; paired values are overwritten
by the scalar loads. The candidate is path-only and receives zero function or
byte credit.

`func_8007EC8C` has complete-body path evidence from the prior increment:
12 cases cover all scalar FPR/FPSCR and HID2-gated paired-single saves, with
HID2 and Gekko `psq_st` shims. Both helpers remain assembly fallbacks in the
inventory pending source-level recovery and target-accurate verification.

All 17 audio verifiers pass. The original-source build succeeds for 115
modules and produces a relocatable object, not a matching DOL. Inventory is
2,381 functions; 1,362 verified; 270,244 game-specific bytes (32.3751%);
664 assembly fallbacks (489,876 bytes); 355 SDK/runtime functions
(172,972 bytes). Reconciliation checks 13 inputs. No whole-game boot/play run
was performed. Original DOL SHA-1:
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Join the FPU restore prefix, synchronization tail, and context helpers into
one `func_8007DF10` reconstruction, then verify the complete routine. Recover
the interrupt saved-register/RFI tail and remaining audio handlers before
continuing across gameplay, frontend, environment, and runtime code.
