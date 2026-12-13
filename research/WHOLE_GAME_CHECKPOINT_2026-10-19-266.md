# Whole-game checkpoint 266 — renderer transfer queue drain

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Reconstructed `func_800B19B8` at `0x800B19B8` as readable C in `research/psr_flush_transfer_queue_candidate.cpp` (240 bytes). It drains the renderer's linked deferred-transfer queue when the pending count is positive, copies each non-null source to its destination, selects the corresponding cache operation from the entry flags, clears node and owner links, and resets the global queue counters. The linked nodes and entry records were inferred from the function's DOL accesses and validated through differential execution.

## Verification

`tools/verify_psr_flush_transfer_queue.py` compared the candidate with the pristine DOL in **372 cases**, covering positive and nonpositive counts, empty and multi-node queues, zero and varied entry counts/sizes, null sources, both cache-operation branches, copies, cleanup, global state, and ABI state. PPC memcpy and cache helpers were captured identically; memory copy effects, arguments, and call ordering were compared. Their internals are outside this function's recovery claim. Result: **PASS**, `build/research/psr-flush-transfer-queue-verification.json`.

Verification report SHA-256: `B57E76E14E57D9DFC29E7694DF97DCA4D7B2D5D55DB9C0495B2EDB3CBBF2C1ED`.  
Candidate source SHA-256: `8CB3F7977A93051B68A37FF98B0C759A4C249E6B8FD32AE81D0CD309C861DF28`.  
Verifier SHA-256: `3A67C4911D352358D2018D55F6370ABECB5E437D9679C385D28F831275E05F40`.  
Candidate ELF SHA-256: `28EC7F1DF2AAC7D4E102C8BCC1C7932948CDA0CAE7D8666361F5198AAEA7328D`.

## Build and inventory

Added the candidate to the original-source relocatable build and its verified-source inventory. `tools/build_original.py` succeeded with **215 source modules**. The aggregate object SHA-256 is `971FA93CB6F7BAB3727751653E798023C882A276701E27C682BCED3DB21A8734`; build manifest SHA-256 is `2FFFF38DB9D244D3250E598E2C97A818139EDBC75800AE2BD133BF110AD27205`.

Inventory and 13-input reconciliation pass. Current inventory: **1,483/2,385 routines**, **293,924** verified total code bytes including 20,416 SDK/runtime bytes, **273,508/771,668** game-specific code bytes (**35.4437%**), **547** assembly fallbacks / **466,196 bytes**, and 355 SDK/runtime routines / 172,972 bytes. Kitchen renderer verification was refreshed after the inventory-script change and passes **1,536** cases.

The original-source build is relocatable and remains nonmatching; no boot or gameplay validation was performed. Whole-game recovery and both completion axes remain unfinished.

## Changed paths

- `research/psr_flush_transfer_queue_candidate.cpp` and `.ld`
- `tools/verify_psr_flush_transfer_queue.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr-flush-transfer-queue-verification.json`
- `build/research/psr_flush_transfer_queue_candidate.o` and `.elf`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-266.md`

## Continuation

Continue with the remaining `Process__10CKitchenSE` branches, composing verified renderer helpers where execution-path evidence supports it. Keep widening coverage across arena special events, player/combat, battle lifecycle, engine/bootstrap, frontend/audio, SDK/runtime, data layout, and original linking. Report readable-source recovery separately from full original binary matching.
