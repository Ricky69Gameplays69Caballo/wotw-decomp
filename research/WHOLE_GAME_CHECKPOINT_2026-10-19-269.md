# Whole-game checkpoint 269 — renderer record payload decoder

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery

Recovered `func_800B1BE0` at `0x800B1BE0` as readable C in `research/psr_renderer_record_decode_candidate.cpp` (152 bytes). The renderer record decoder reads the input count and stride, returns those through output pointers, reuses an existing buffer when one is present, or allocates a 32-byte-aligned buffer and copies the payload. It writes the decoder flags, source pointer, buffer size, and allocation pointer into the output record and returns the buffer pointer.

## Verification

`tools/verify_psr_renderer_record_decode.py` compared the candidate with the pristine DOL in **720 cases**. Cases include zero and varied counts/strides, aligned-size boundaries, cached and absent buffers, allocation capacity success/failure, payload copies, metadata and return values. `func_800B1AA8` executes from the DOL; memcpy arguments and payload effects are modeled and compared identically; `func_800B9E08` is intercepted as the capacity-error dependency. Those helper internals are outside this routine's recovery claim. Result: **PASS**, `build/research/psr-renderer-record-decode-verification.json`.

Verification report SHA-256: `E972C14FD80BECD04288B0D1F4EEDFE6ADED20B56D0130BD713009C05477B9AE`.  
Candidate source SHA-256: `57D981EEAD10745B7305AD1810FF4C5D1AFF704A01578DF41359A5F646D39985`.  
Verifier SHA-256: `2EA5381C18CD5901C8EF717A33C4E8B1898ECE8D6775C3064987D28459C45BFC`.  
Candidate ELF SHA-256: `D80D8A1E11AFF3E8F562BA911652C7334E87462A99806476263B95FFF295AAA2`.

## Build and inventory

Added the decoder source to the original-source relocatable build and verified-source inventory. `tools/build_original.py` succeeded with **218 source modules**. Aggregate object SHA-256: `E77DF5731A547E74999E6923EEA4C51F35D7E7D38803FCF646208AC4D0949299`; build manifest SHA-256: `C8332AF5C5B6F26A917DA460E796553D2E6CEE9EDCBC9024A2687A181264FD0D`.

Inventory refresh and 13-input reconciliation pass. Current inventory: **1,486/2,385 routines**, **294,812** verified total code bytes including 20,416 SDK/runtime bytes, **274,396/771,668** game-specific code bytes (**35.5588%**), **544** assembly fallbacks / **465,308 bytes**, and 355 SDK/runtime routines / 172,972 bytes. Kitchen renderer verification was refreshed after the inventory-script change and passes **1,536** cases.

This is behavioral/source verification, not an exact compiled-body match. The relocatable build remains nonmatching; no boot or gameplay validation was performed. Whole-game recovery and both completion axes remain unfinished.

## Changed paths

- `research/psr_renderer_record_decode_candidate.cpp` and `.ld`
- `tools/verify_psr_renderer_record_decode.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/psr-renderer-record-decode-verification.json`
- `build/research/psr_renderer_record_decode_candidate.o` and `.elf`
- `build/research/kitchen-render-verification.json` (refreshed)
- `build/original-build/original_recovered_all.o` and build manifest
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-269.md`

## Continuation

Compose this decoder into the verified descriptor parser and cursor advance routine in a direct differential test, then compose the shared renderer cursor chain into Kitchen and other arena paths. Continue recovering the main Kitchen event state/camera/audio branches and widen implementation across all remaining game subsystems. Keep source behavior verification separate from instruction matching and record any helper internals that remain unrecovered.
