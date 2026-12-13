# Whole-game decompilation checkpoint — 2026-10-18 FilterInvalidInputs complete

## Completed this increment

Recovered the complete `FilterInvalidInputs__11CPlayerAnimUl` routine (DOL `0x8003823C-0x80038DF0`, 2,996 bytes) as readable C++ composition in `research/player_input_candidates.cpp`. Added `FilterInvalidInputsWholeCandidate` to compose the state masks, environment/effect dispatch, event and cooldown logic, mode/state masks, distance gates, and grab/owner filters in original execution order.

The full-function differential verifier `tools/verify_filter_invalid_inputs_full.py` passes 1,536 executions against pristine DOL code. It compares returned input words, the full animation object, owner output neighborhoods, and ordered dependency arguments/results. `ObjectInRange`, `CreateEffect`, `IsOtherPlayerGrabable`, and `func_800482A8` are controlled identically in the two runs. The passing report is DOL- and source-hash-bound at `build/research/filter-invalid-inputs-full-verification.json`; inventory integration now grants function-level credit to the original DOL routine.

All six supporting path checks were rerun against the corrected shared source and pass: 4,096 state-mask cases, 60 environment/effect cases, 4,096 event/timer cases, 9,216 mode/state-mask cases, 1,264 distance/gate cases, and 7,272 grab/owner-filter cases. Fixing the mode/timer verifier's overlapping sentinel fixture exposed two missed behaviors, now corrected: the active cooldown clears input bit 0 whenever the timer is active and the player is vulnerable, and the state-12 flag update sets bit `0x00010000`.

## Build and whole-game status

The original-source relocatable build succeeds. Inventory and reconciliation complete successfully. The current inventory reports 2,379 functions total, 1,351 verified (267,240 total bytes, including 246,824 game-specific bytes; 31.99% of game-specific code), 671 assembly fallbacks (491,020 bytes), and 355 SDK/runtime functions (172,972 bytes). The build is not yet a matching DOL. Baseline manifest and original game assets remain unchanged.

## Continue next

Keep the complete decompilation goal active. Move to the next high-value assembly-backed player/combat routine, then continue battle lifecycle, arena/event logic, frontend/audio/runtime, and original DOL data/layout/build recovery. Prefer complete functions with hash-bound differential evidence, update inventory and checkpoints at each substantial increment, and retain the full-game goal as unfinished.
