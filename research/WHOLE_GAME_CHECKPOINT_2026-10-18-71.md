# Whole-game decompilation checkpoint — audio copy and OSContext routines

## Recovered routines

Expanded `research/audio_stream_helpers_candidates.cpp` with three routines:

- `func_8007D120` (120 bytes): audio-stream copy path, including aligned word copies, byte copies, the busy flag, and zero-length one-iteration behavior.
- `func_8007D198` (16 bytes): clears the copy busy flag and returns zero on the failure path.
- `func_8007D1A8` (240 bytes): audio-related OSContext callback. It checks two global gates, optionally calls the secondary handler, applies the audio callback-mode gate, enables the OSContext FPU bit, validates/corrects the saved PC around `OSDisableInterrupts`, and extracts an mfspr destination field into the audio reader globals.

`audio_copy_payload_impl` now implements the copy semantics shared by the copy primitive and packet-forwarding helper. The small r31 ABI shims remain on the two original entries whose reader context is passed in the nonvolatile register.

## Differential evidence

`tools/verify_audio_stream_helpers.py` passed 378 paired original-DOL/candidate cases. Coverage includes all 16 source/destination alignments for 14 lengths, five overlapping copy ranges in both directions, the zero-length copy edge, four failure-return flag values, the string and packet helpers, and 26 OSContext callback scenarios across global gates, modes, callback results, mfspr instruction encodings, and OSDisableInterrupts PC-range adjustment. The verifier compares affected context, reader, destination and source memory; callback order and defined arguments; return values; r31 and stack restoration. `func_80080674` and the audio/exception callbacks are paired capture doubles; this does not verify those dependency bodies or real DSP/hardware effects.

## Build and inventory

The 114-source original-source relocatable build succeeded. Inventory and reconciliation passed. Current inventory: 2,381 routines; 1,361 verified; 270,176 total verified code bytes; 249,760 / 771,668 game-specific bytes (32.3663%); 665 assembly fallbacks (489,944 bytes); 355 SDK/runtime routines (172,972 bytes). All three routines above and the preceding two string/payload entries are recorded as `RECONSTRUCTED_VERIFIED` and compiled into the relocatable bundle.

This is not a matching DOL. The legacy compiler remains unavailable. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` is unchanged. Whole-game recovery remains active and incomplete.

## Evidence hashes

- `research/audio_stream_helpers_candidates.cpp`: `bcf7620d99ebe35a370c7cf9c634d6889b4518d74023557577f63f08eb50d79c`
- `research/audio_stream_helpers_candidates.ld`: `a301f389de2a29b836a1ceda1200f49f5a26108add5d78b240a882cb4a58b591`
- `tools/verify_audio_stream_helpers.py`: `ace459b97783773ac5b80f5a685ee8d77adf47fc0e355b8aaa69afdcbc2d6e1e`
- `tools/build_full_game_inventory.py`: `6f02e97eceb079897582e802a5f4df6bf21a2ebe7aa91056dd2022874dc0533f`
- `build/research/audio-stream-helpers-verification.json`: `ec88e09dd6f38fc157d5e96ad6ae0f15f6291b61af111a032f33afc429db3bd4`
- `build/research/audio_stream_helpers_candidates.elf`: `c213031f6765b17c595abba3f18b769cb011a052ed48a70a204e5a0a70c30e9d`
- `build/original-build/original_build_manifest.json`: `86b1567a85d25e018a651bbeb0cf33eabb5ec63bcc23ac46845a0c51791983c1`
- `research/FULL_GAME_PROGRESS.json`: `8494a755a2e80597561bf89a752bf646f2fa90e0b1d75cd890a3db51ce60d06a`
- `research/MERGED_DECOMP_PROGRESS.json`: `4d419dd9038a320d6f118568ab753b55866c7bd6a057b1e6c81817a843cc74e3`

## Next work

Recover the complete audio parser/state machine in `func_8007D2FC` and its callers, then resume the high-impact CEnvironment renderer and object-state routines. Continue across all executable subsystems without treating this increment as whole-game completion. `NEXT_STEPS.txt` is updated.
