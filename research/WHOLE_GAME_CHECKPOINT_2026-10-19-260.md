# Whole-game checkpoint 260 — kitchen event renderer

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovered routine

Reconstructed `Render__10CKitchenSE` at `0x8006F68C` (984 bytes) as readable C. It queues the kitchen event's render objects, computes the transition opacity/scale, and updates alpha for the steam/frost and scene records. The original inclusive pointer loop includes the word at `this + 0x24`; transition opacity uses the integer ramp `floor(counter * 127 / 52)`, and the object scale uses the original 52-frame divisor and 0.3 constant.

The implementation is `research/kitchen_render_candidate.cpp`, now included in `tools/build_original.py` and recognized by the full-game inventory. It is compiled into the original-source relocatable bundle. Renderer calls are still dependencies and are intercepted identically in the focused test.

## Verification

`tools/verify_kitchen_render.py` compiled the PPC candidate and compared it with the pristine DOL in **1,536 cases**: all 256 byte values for each of six event phases. The test compared all renderer call arguments/order, event bytes, the complete object table, stack/SDA/LR, saved GPR/FPR state, and preserved CR. `PSR_ClipAndAddObjectToRenderList@0x800B8B68` and `PSR_SetObjectAlpha@0x800B1F58` were intercepted identically, so their internal effects are outside this function's claim. Result: **PASS**, `build/research/kitchen-render-verification.json`.

Report SHA-256: `7E2F34919C8A84892F3A549138DDC7B0B68EDB790BF68A07EC2FF7DCF960316D`.  
Candidate source SHA-256: `C4149B9B185E99AA5634A82F6A98BA941CD04490E958BB8ECAB15BBDC22CE8FB`.  
Linker script SHA-256: `AD24C3DFD94AFD315DEB8A7799CE34B68348C31D52DF3143D4DE0B0E0F313B9E`.  
Verifier SHA-256: `740157DF6D88A5041980016628BD4FF192CBE7CAB65306602147AB43947DDFDC`.

## Build and inventory

The original-source relocatable build succeeded with 210 source modules; its object is `build/original-build/original_recovered_all.o` (SHA-256 `1CAFEDC1C93DBC057807670ED737347E55869B9563223A1A6F1AF0D6D881947B`). The refreshed inventory and 13-input reconciliation succeeded. Inventory: **1,481/2,385** routines verified; **293,496** total verified bytes including 20,416 SDK/runtime bytes; **273,080/771,668** game-specific bytes (**35.3883%**); **549** assembly fallbacks totaling 466,624 bytes; 355 SDK/runtime routines totaling 172,972 bytes. The relocatable object remains nonmatching; no boot or gameplay validation was performed.

Build manifest SHA-256: `28360EBD51D74F6041043DEBF52F1DE25D82EDEA7D5F2971F2C50FF62C82BBDF`.  
Progress JSON SHA-256: `B7EF3FD47F55E07251263089C183AF0E7B9653D9A2B36F43166CF5E9ABA0796A`.

## Changed paths this checkpoint

- `research/kitchen_render_candidate.cpp`
- `research/kitchen_render_candidate.ld`
- `tools/verify_kitchen_render.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/kitchen-render-verification.json`
- `build/research/kitchen_render_candidate.o`
- `build/research/kitchen_render_candidate.elf`
- `build/original-build/kitchen_render_candidate.o`
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json`
- `research/FULL_GAME_PROGRESS.md`
- `research/MERGED_DECOMP_PROGRESS.json`
- `research/MERGED_DECOMP_PROGRESS.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-260.md`

The workspace is not a Git checkout, so this relative changed-path list is the checkpoint delta; `BASELINE_MANIFEST.json` was preserved.

## Continuation

The whole-game objective remains unfinished. Continue the kitchen water/freezing process and other arena-event logic, then broaden recovery across player/combat, match lifecycle, engine/data layout, and the remaining world/audio/platform runtime. Keep the complete DOL/build axis separate from readable-source recovery; do not claim a matching DOL or boot/play validation.
