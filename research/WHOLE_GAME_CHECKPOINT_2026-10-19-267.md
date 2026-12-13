# Whole-game checkpoint 267 — shared renderer cursor advance

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Recovered `func_800B1EC4` at `0x800B1EC4` as readable C in `research/psr_renderer_cursor_advance_candidate.cpp` (148 bytes). This shared PSR renderer helper validates the active object's entry count and data pointer, increments and bounds the cursor index, clears its previous per-entry state, then invokes `func_800B1C78` to advance the underlying data cursor. The latter's internals remain a separate recovery target.

## Verification

`tools/verify_psr_renderer_cursor_advance.py` compared candidate and pristine DOL in **360 cases**. Fixtures covered zero and varied counts, null/non-null data pointers, index boundaries and 32-bit wraparound, and varied downstream return/mutation behavior. The verifier intercepted `func_800B1C78` identically, captured its cursor argument and pre-call reset bytes, then compared final memory, result, call behavior, callee-saved registers, floating-point registers, and stack/global ABI state. The dependency's internals are excluded. Result: **PASS**, `build/research/psr-renderer-cursor-advance-verification.json`.

Verification report SHA-256: `292676C5710117F67A79507B332813F3AE34D6DBAE3D0C83994EAC8A741F272C`.  
Candidate source SHA-256: `A0F1C651A1F47191317F14C3F19670784242C6223CD8084B4CB7CC2EC3FF7F42`.  
Verifier SHA-256: `452AAD3564E2EDBC6CFC20F88E4E32EAB2A123D897B23BFD017D7607A50B6412`.  
Candidate ELF SHA-256: `156ED9F28127B28B3A5B1470586123172F69ACF68A2BCA6DF6749D176F0A008C`.

## Build and inventory

Added the candidate to the original-source relocatable build and verified-source inventory. `tools/build_original.py` succeeded with **216 source modules**. Aggregate object SHA-256: `D24B95C0468EE8E24AD39D15ED2D340D722F495FC49991DE14B14FCCC6AFADA3`; build manifest SHA-256: `E24E12D1DEAC925FEDB606358BF3B6D927E794B23A4682F94A42432FF77C6730`.

Inventory refresh and 13-input reconciliation pass. Current inventory: **1,484/2,385 routines**, **294,072** verified total code bytes including 20,416 SDK/runtime bytes, **273,656/771,668** game-specific code bytes (**35.4629%**), **546** assembly fallbacks / **466,048 bytes**, and 355 SDK/runtime routines / 172,972 bytes. Kitchen renderer verification was refreshed after the inventory-script change and passes **1,536** cases.

This is behavioral/source verification, not an exact compiled-body match. The relocatable build remains nonmatching; no boot or gameplay validation was performed. Whole-game recovery and both completion axes remain unfinished.

## Changed paths

- `research/psr_renderer_cursor_advance_candidate.cpp` and `.ld`
- `tools/verify_psr_renderer_cursor_advance.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr-renderer-cursor-advance-verification.json`
- `build/research/psr_renderer_cursor_advance_candidate.o` and `.elf`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-267.md`

## Continuation

Use this recovered helper in differential compositions for the Kitchen, Beach, Cabin, Market, Ship, Wild West, and other callers, then return to the unresolved Kitchen stage/camera/audio logic. Continue widening implementation and verification across gameplay and other executable subsystems. Maintain separate accounting for readable source recovery and whole-binary matching.
