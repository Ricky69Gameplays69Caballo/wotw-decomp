# Whole-game decompilation checkpoint — frontend list cleanup

## Recovery increment

Recovered `func_800CFD58` (96 bytes) as readable C++ in
`research/frontend_misc_candidates.cpp`. It saves a cleanup context, walks the
frontend linked list at `_SDA_BASE_-0x74F8`, disposes each node's payload at
offset `+8`, clears the global list head, and restores the context. Eight
pristine-DOL cases compare empty and populated lists, callback order/arguments,
list and global memory, stack, preserved GPRs, and FPR state. The three
callback/helper bodies are intercepted at their entries and excluded as
dependencies.

The prior increment recovered adjacent `func_800CFD24` (52 bytes), which
clears the same global and forwards two float configuration values to its
helpers. Its 12 DOL cases include signed zero, normal values, subnormal,
maximum finite, NaN, and infinity. Both routines are compiled into the original
source bundle.

The original-source build succeeds for 116 modules and produces a relocatable
object, not a matching DOL. Inventory is 2,381 functions; 1,364 verified;
270,392 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728
bytes); and 355 SDK/runtime functions (172,972 bytes). Reconciliation checks
13 inputs. Original DOL SHA-1:
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Return to player/combat at the post-query portion of `func_8004AFAC`
(`0x8004B5A0` onward), then continue the audio context routine and broader
gameplay, battle, arena, bootstrap, and executable-layout work.
