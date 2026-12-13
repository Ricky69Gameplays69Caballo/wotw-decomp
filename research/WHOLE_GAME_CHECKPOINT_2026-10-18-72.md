# Whole-game decompilation checkpoint — audio parser DOL map

## Parser analysis added

Added `research/audio_command_parser_map.md` for `func_8007D2FC` (2,112 bytes).
It records the reader-state offsets observed in PPC, the mode initialization and
error flow, and all 20 command table entries recovered directly from DOL data
at `0x80183AC0`. The table routes command IDs 0–19 to handlers within this
audio reader/DSP code, including payload copy/cache policies, linked-record
serialization, DSP transfer/control, and the common restore path.

This is a DOL-backed analysis map. It is not readable C recovery, does not
replace any assembly, and adds no verified-function or verified-byte coverage.
The exact callback contracts, some command payload layouts, and real hardware
effects still need recovery and differential evidence.

## Build and inventory

The original-source bundle rebuilt successfully with `tools/build_original.py`.
The relocatable bundle remains 114 modules and is not a matching DOL. The
refreshed inventory reports 2,381 routines, 1,361 verified, 270,176 total
verified code bytes, 249,760 / 771,668 game-specific bytes (32.3663%), 665
assembly fallbacks (489,944 bytes), and 355 SDK/runtime routines (172,972
bytes). `tools/reconcile_decomp_progress.py` passed with 13 inputs. The target
`func_8007D2FC` remains `ASSEMBLY_FALLBACK`, `unverified`, and unmatched.

## Baseline integrity and hashes

The baseline manifest was not edited. DOL SHA-1 remains
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

- `research/audio_command_parser_map.md` SHA-256: `35da801f9b71ace2c8e53cdd45cf08fe6b28863854c3dc3d7bf8386247eda50e`
- `build/original-build/original_build_manifest.json` SHA-256: `86b1567a85d25e018a651bbeb0cf33eabb5ec63bcc23ac46845a0c51791983c1`
- `research/FULL_GAME_PROGRESS.json` SHA-256: `8494a755a2e80597561bf89a752bf646f2fa90e0b1d75cd890a3db51ce60d06a`
- `research/MERGED_DECOMP_PROGRESS.json` SHA-256: `4d419dd9038a320d6f118568ab753b55866c7bd6a057b1e6c81817a843cc74e3`

## Next work

Start implementing and verifying readable command-handler behavior from the
map, beginning with payload framing and callback contracts. Continue through
all 20 table entries and mode/exception paths before claiming the containing
routine. Then resume the high-impact `RenderObjects__12CEnvironment` and
`func_80031FBC` work, while continuing across the whole executable. See
`NEXT_STEPS.txt` for the live backlog.
