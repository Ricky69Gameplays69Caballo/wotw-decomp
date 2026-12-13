# Whole-game decompilation checkpoint — 2026-10-18 player input mode/state block

## Current increment

Added a readable C++ draft and a differential verifier for the mode/state mask block at `0x800385B0-0x800388EC` (828 bytes) in `research/player_input_candidates.cpp` and `tools/verify_player_input_mode_state_mask_path.py`. It is deliberately not counted as verified: the first failure after the current mask translation is mode `2`, owner mode `0`, character `9`, invulnerability `0`, proximity result `99`, and owner gate `1`. The candidate clears bit `0x40` where the DOL output preserves it; input low word is `0x68C83141`, expected `0x68C83140`, candidate `0x68C83100`. The original path trace reaches `0x80038818` and `0x80038828`; more register-level investigation is needed before crediting this slice. The verifier report remains `not_verified`.

The initial apparent mismatch was partly a verifier bug: it used literal integers rather than Unicorn's `UC_PPC_REG_3/4` identifiers. That is fixed. A remaining semantic mismatch persists. Do not treat the current 828-byte candidate as evidence of recovery until the full suite passes.

## Preserved evidence and build

After the shared candidate source changed, all three prior contiguous input-filter verifiers were rerun and pass: 4,096 cases for `0x80038258-0x8003831C`, 60 cases for `0x8003831C-0x800383BC`, and 4,096 cases for `0x800383BC-0x800385B0`. The original-source relocatable build, full inventory generation, and reconciliation all succeed. The inventory remains 2,379 routines: 1,350 verified, 264,244 code bytes (243,828 game-specific bytes; 31.60% of the 771,668-byte denominator), 672 assembly fallbacks / 494,016 bytes, and 355 SDK/runtime routines / 172,972 bytes. This remains a nonmatching relocatable build, not a matching DOL.

The pristine DOL SHA-1 and baseline manifest are unchanged. No proprietary assets were modified.

## Next work

Resolve the mask-block mismatch using actual register values at each executed PPC instruction; confirm `r23/r24` fixture state and whether a register-dependent precondition from the preceding code must be established. Keep the verifier bound to the pristine DOL and source hashes. Once verified, register the path separately in the inventory (no full-function or byte credit). Then continue through the rest of `FilterInvalidInputs` to `0x80038DF0`, including dependency calls and animation/cooldown branches, before moving on through player/combat, battle lifecycle, arenas/events, frontend/audio/runtime, and full original build/data matching. Whole-game recovery remains unfinished.
