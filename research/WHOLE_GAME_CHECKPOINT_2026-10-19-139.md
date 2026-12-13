# Whole-game decompilation checkpoint — subtype-2 pickup and mine dispatch

## Recovery increment

Added `Func80031FBCState3Subtype2PostSelectionPath` to `research/environment_process_paths.cpp`. It reconstructs the selected-player dispatch for object kinds 5, 6 and 8 from `0x800324A0` through the shared cleanup: kind 5 updates the selected player's stat, starts and releases a generic sound handle, then destroys the object; kind 6 obtains the bounded random choice, normalizes zero to one, invokes pickup, then destroys the object; kind 8 destroys the mine object and invokes the stand-on-mine action. The shared 50-slot cleanup is included. The selected-player prefix is reused from the separately verified path.

The new verifier passes 478 pristine-DOL comparisons across all 50 object slots, four player-record positions, kind 5/6/8 behavior, stat clamp inputs and both deterministic random outcomes. It captures callback arguments/order at verified service entry points and executes the separately reconstructed/verified `func_80047C9C`. Callback internals, including `PickupPowerup__7CPlayerfUc` and `StandOnMine__7CPlayerf`, remain outside this path claim and are not recovered as full routines.

All ten `func_80031FBC` environment-path verifiers were rerun after the shared source change and pass 11,101 combined comparisons. The 5,548-byte parent routine remains assembly-backed; other state-3 subtype paths and the rest of the whole-game backlog remain incomplete. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The original-source relocatable bundle builds successfully with 120 source modules/121 artifacts. `original_recovered_all.o` SHA-256: `8bbcdb5dbef0fc2fb4ef1e0d9b352cf84f7e11186e4bd452d4e883cf75ab36ef`; it is not a matching DOL. The inventory includes ten current path-only entries, with zero function/byte credit. Whole-function coverage remains 1,365/2,381 routines and 270,452/771,668 game-specific bytes (32.4020%), with 661 assembly fallbacks/489,668 bytes and 355 SDK/runtime routines/172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was run.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `79ef423b559c1e81d7ec40e44fa51660364f531a1fc799f2a20fd6e1ad25b124`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_state3_subtype2_dispatch.py` — SHA-256 `28a38b7fb09b7be6bb002e0211347c04533e1bc809179220b7b6ac278226d303`
- `tools/build_full_game_inventory.py` — SHA-256 `0ee76c0d68b9e4535afdffee8801263ff7b3da5a318867fc1423956503668d07`
- `build/research/environment-state3-subtype2-dispatch-verification.json` — SHA-256 `7db724991b97f3c49104703264966e66378abe3aaf6319745fef0196ed4604b9`
- Nine sibling environment-path reports refreshed with the shared source hash
- `research/FULL_GAME_PROGRESS.json`, `.md`, merged reconciliation output, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`

## Next

1. Recover the no-winner subtype-2 continuation at `0x8003256C–0x800325B0`, including timer/transition behavior and its object-kind conditions.
2. Continue remaining `func_80031FBC` states and compare fixtures against real environment/player layouts.
3. Continue whole-game recovery across collision/movement callers, player/combat, lifecycle, arena events, frontend, audio/runtime and executable layout/matching.

The whole-game decompilation remains active and incomplete.
