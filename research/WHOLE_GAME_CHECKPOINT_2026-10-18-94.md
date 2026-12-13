# Whole-game decompilation checkpoint — frontend initializer

## Recovery increment

Recovered the complete 52-byte `func_800CFD24` body as readable C++ in
`research/frontend_misc_candidates.cpp`. It clears SDA global
`_SDA_BASE_-0x74F8`, loads floats from `_SDA_BASE_-0x6610` and
`_SDA_BASE_-0x660C`, and calls `func_800D076C` then `func_800D0764` with those
values. Twelve pristine-DOL cases compare helper order and exact FPR arguments,
global memory, stack, ABI-preserved GPRs, and all FPR state. The helper bodies
are intercepted at their boundaries and excluded as dependencies.

The candidate is included in the original-source relocatable build. That build
now includes 116 modules, but it is not a matching DOL. Inventory records
2,381 functions; 1,363 verified; 270,296 game-specific bytes (32.3818%);
663 assembly fallbacks (489,824 bytes); and 355 SDK/runtime functions
(172,972 bytes). Reconciliation checks 13 inputs. Earlier audio context
helper path evidence remains separate and receives no routine or byte credit.

Original DOL SHA-1:
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Inspect and recover the adjacent frontend progression routine at `0x800CFD58`,
then return to joining the audio context paths into a readable full
`func_8007DF10` reconstruction. Continue whole-game recovery across player,
battle, world, engine, frontend, audio, runtime, and executable layout.
