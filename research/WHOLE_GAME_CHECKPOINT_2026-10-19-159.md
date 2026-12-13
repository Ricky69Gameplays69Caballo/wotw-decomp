# Whole-game decompilation checkpoint — common logarithm wrapper

## Recovery increment

Reconstructed complete 300-byte `func_800C78F8` in `research/frontend_misc_candidates.cpp`. It computes the common logarithm, handling zero, signed negative inputs, positive subnormals, infinities, and NaNs, and uses the original DOL `func_800C7A24` natural-log reducer for the normalized mantissa. Its 128 bit-for-bit DOL comparisons cover signed zeros, subnormal boundaries, normalized values, maximum finite values, infinities, NaN, negative inputs, and randomized 63-bit inputs. The helper `func_800C7A24` remains assembly-backed.

The combined frontend verifier passes 1,826 cases across twenty-two routines. Shared cleanup verifier passes 8 cases. Original-source relocatable build, inventory, and 13-input reconciliation pass.

Inventory reports 1,386/2,381 routines and 273,120/771,668 game-specific bytes (32.7478%); 640 assembly fallbacks/487,000 bytes; 355 SDK/runtime routines/172,972 bytes. The object is not a matching DOL; no boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`; target DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence and changed paths

- `research/frontend_misc_candidates.cpp` — SHA-256 `826aee31259ea5db723347b728001683f35baf10c660e3dd189f000542119718`
- `tools/verify_frontend_misc_init.py` — SHA-256 `f9a1f2ad3292d429da6c5ca1f8025cc83bf81b6a7dadee05dd566e94efde86b3`
- `tools/build_full_game_inventory.py` — SHA-256 `df399a8e720fb15cd61171f452164670c34490b5b6630ff3f018cfdd87e98de1`
- `build/research/frontend-misc-init-verification.json` — SHA-256 `7a6881f4538498cc08bf868e7334e10f96e2f29eabccb51739373c5514d77481`
- `build/research/frontend-misc-cleanup-verification.json` — SHA-256 `a9dd354725eec8bb6de996454f8d0b4f6e1959e16e67b987b781aa685e009240`
- `build/original-build/original_recovered_all.o` — SHA-256 `0a8ffa44aed86000b401261d39d338a9f32ce7dfb29c3fd60d12fd5f28bf9d51`
- `build/original-build/original_build_manifest.json` — SHA-256 `d42b4bcc316b8b1d62461cc1713e4c02409b9101b6b461e1c424de7b68d2a270`
- `research/FULL_GAME_PROGRESS.json` — SHA-256 `955f1b1127de97a31b073901f6a723bde5e6aaba875524d2eb98c23eb1a5d8d9`
- `research/MERGED_DECOMP_PROGRESS.md` — SHA-256 `a8b3cf122a3f74dfbcbe1996b65afee7da6b529a44b76c2ff1f8ee8a3aea3ce4`

## Next

1. Recover `func_800C7A24` natural-log reduction and polynomial evaluation, removing the DOL dependency from `func_800C78F8`.
2. Continue `func_80031FBC` environment/collision paths and recover more game-owned routines.
3. Continue remaining game-owned fallbacks across collision, player/combat, arena logic, frontend and audio/runtime; pursue executable matching separately.

Whole-game decompilation remains active and incomplete.
