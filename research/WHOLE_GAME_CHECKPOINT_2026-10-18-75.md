# Whole-game decompilation checkpoint — audio reader command handlers

## Command-read loop and payload handlers

Added `AudioReaderEmptyOpcodeReadDispatchPath` and its differential verifier.
The candidate models a complete read/dispatch iteration from `0x8007D560` to
the dispatch join at `0x8007D63C`. It covers the five empty table entries
(opcodes 0, 7, 9, 10, and 13), the zero-count retry, and raw read counts below,
at, and above the `0x8008` clamp. `tools/verify_audio_reader_empty_opcode_path.py`
passed 30 DOL cases, comparing callback sequence/arguments, reader state, the
dispatch flag, stack, and `r31`. Read callbacks are paired doubles.

Added readable candidates for the opcode-1 and opcode-2 payload handlers.
Differential work established their opposite copy directions: opcode 1 copies
the staged buffer at `+0x708` to the reader-relative destination encoded at
`+0x704`, while opcode 2 copies from that reader-relative address into staging.
Opcode 1 submits an 8-byte header; opcode 2 submits header plus payload length.
`tools/verify_audio_reader_payload_handlers.py` passed 224 cases across 14
lengths and eight offsets, including all source alignments, zero length, and
overlapping source/destination ranges. It compares full reader memory,
callback arguments, stack, and `r31`; the submit callback returns zero.

The existing unsupported-mode path (512 cases), accepted mode-2/mode-3 setup
path (108), and five audio helper routines (378) were rerun after the shared
source change. All reports pass and are hash-bound. The four reader slices are
integrated as `verified_path_segment` entries with no full-function or byte
credit. `func_8007D2FC` remains a 2,112-byte unverified assembly fallback.
Nonempty opcodes 3/4, command errors, status paths, handlers 5/6/8/11/12/14–19,
and exception returns remain incomplete.

## Build and whole-game status

`tools/build_original.py` succeeded with the 114-source relocatable bundle.
`tools/build_full_game_inventory.py` reports 2,381 routines, 1,361 verified,
270,176 verified code bytes, 249,760 / 771,668 game-specific bytes (32.3663%),
665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime routines (172,972
bytes). `tools/reconcile_decomp_progress.py` passed with 13 inputs. The path
work does not alter routine counts or byte coverage. The relocatable object is
not a matching DOL; whole-game boot/play verification is not available.

DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence hashes

- `research/audio_command_parser_map.md`: `2ab11d2778254570a84c58a8502766a118c87c00f27e4ba89e94e45036490a5a`
- `research/audio_stream_helpers_candidates.cpp`: `346b632a82f0d0ac34f954984818cacc3a8c670dcd86b465bbc63bc99b9aae93`
- `research/audio_stream_helpers_candidates.ld`: `532d4aa98994d220257bcd4074ffec8fcdbea92a4bf0dddc1c0578fae5276c3d`
- `tools/verify_audio_reader_unsupported_mode.py`: `df7c76a87eb8df08c39d3d035fdff4e237a352aaa54279444e845203dda7920f`
- `tools/verify_audio_reader_supported_mode_setup.py`: `0f39b49c187419c7749513c4c17834ee19b8c8bd1ef28cbaf64aad467cef3437`
- `tools/verify_audio_reader_empty_opcode_path.py`: `63c0bdcea596ae19bd537eb3364c4d35a7f6c33520fcb45c19606e2869a1b20f`
- `tools/verify_audio_reader_payload_handlers.py`: `16a6d6e7bf889a57d896ad56bce7a64b4f3a02c6ae3ada376e7e655959d17f23`
- `tools/verify_audio_stream_helpers.py`: `ace459b97783773ac5b80f5a685ee8d77adf47fc0e355b8aaa69afdcbc2d6e1e`
- `tools/build_full_game_inventory.py`: `87b783c4f590ba1f753fcba04cbc8944b2bb43b90a5991e6908fe2f86bb3e46b`
- `build/research/audio-reader-unsupported-mode-path-verification.json`: `b5a76e56236e5a2241c7a0beb6217f9854a115414ed35e658fc012c5c2d0159d`
- `build/research/audio-reader-supported-mode-setup-verification.json`: `a9d43ae4418c21b5024cea1f10d54fe73058dc887598b5c1f82a425fd996a55a`
- `build/research/audio-reader-empty-opcode-path-verification.json`: `e28595e62278de566147418e767ef8048abbbd9fbf4ce9070b2287ec6fe7bc64`
- `build/research/audio-reader-payload-handlers-verification.json`: `a4d68c0960ae3a256c0770fd326141383088c96424d917f3ebbf4d18d6ac7638`
- `build/research/audio-stream-helpers-verification.json`: `3265a149549e25725ba1f46bd317bb1544ff0eca2282e99e1b8439b75c4acad0`
- `build/research/audio_stream_helpers_candidates.elf`: `c7c076f4c06485329c79b02a66e1dadd0f670dad58e2ce0ab8a6b1972c119a21`
- `build/original-build/original_build_manifest.json`: `4d3f231644bad242dd38257a52510fd58fcdf0299d2cb2ac8fc5713b623b15a8`
- `research/FULL_GAME_PROGRESS.json`: `84ef86803b74676e496f25b1bf08b44f7db7e01589a5e867e297e8b1e99b98af`
- `research/MERGED_DECOMP_PROGRESS.json`: `4d419dd9038a320d6f118568ab753b55866c7bd6a057b1e6c81817a843cc74e3`

## Next work

Continue parser recovery with opcode 3/4 destination and ARAM/cache policies,
then command status/error branches and the remaining handlers. After the audio
parser, resume `RenderObjects__12CEnvironment` and object-state processing,
terrain collision/movement, and the remaining game systems. See
`NEXT_STEPS.txt` for the active backlog.
