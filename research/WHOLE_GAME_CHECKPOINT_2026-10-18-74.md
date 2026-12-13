# Whole-game decompilation checkpoint — audio reader setup paths

## Mode-2/mode-3 setup recovery

Added `AudioReaderSupportedModeSetupPath` to
`research/audio_stream_helpers_candidates.cpp`. It reconstructs the accepted
mode-2/mode-3 setup path of `func_8007D2FC`: copy the 28-byte mode config,
clear reader fields, register the exception callback, invoke the configured
reader setup callback, construct DSP flags, scan the DSP halt-word list, and
issue four cache flushes plus four 0x100-byte calls to `func_80089DD8`.

`tools/verify_audio_reader_supported_mode_setup.py` passed 108 original-DOL
comparisons: both modes, all eight Boolean combinations for the three DSP
flags, an additional truthy edge-value combination, the unmodified DSP image
sentinel path, and forced mismatch exits at each of the first five table
positions. It compares callback order and arguments, all 0x800 bytes of reader
state, the 0x100-byte DSP image, stack pointer, and `r31`. Configured callbacks,
`func_8007E87C`, `func_8007F390`, `DCFlushRange`, and `func_80089DD8` are paired
logging doubles; their implementations and hardware effects are outside the
claim.

The unsupported-mode path remains verified for 512 values, including the
observed `r31` result. The five previously recovered audio helper routines
were reverified for 378 cases after the shared source changed.

Both parser reports are hash-bound and recorded as `verified_path_segment`.
Neither grants function or byte credit. `func_8007D2FC` remains a 2,112-byte
unverified assembly fallback; command parsing, handlers, exception-driven
paths, and mode 4 remain incomplete.

## Build and whole-game status

`tools/build_original.py` succeeded with the 114-source relocatable bundle.
`tools/build_full_game_inventory.py` reports 2,381 routines, 1,361 verified,
270,176 verified code bytes, 249,760 / 771,668 game-specific bytes (32.3663%),
665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime routines (172,972
bytes). `tools/reconcile_decomp_progress.py` passed with 13 inputs. Function
counts and byte coverage are unchanged by these path-only increments. The
relocatable object is not a matching DOL; no whole-game boot/play verification
exists.

DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence hashes

- `research/audio_command_parser_map.md`: `047492b66dc8f5172f24c36d1abd275fdc082866c3ee0dedad3ed14804fa54b5`
- `research/audio_stream_helpers_candidates.cpp`: `1cbd8a0fcf02cb4c7424c4f550fbd60d120f9e2ea53576c31c850aba6e66c927`
- `research/audio_stream_helpers_candidates.ld`: `1c70476fc93e98682f3b313ec40536736dd2ade0a175773b2103fcccfdb54456`
- `tools/verify_audio_reader_unsupported_mode.py`: `df7c76a87eb8df08c39d3d035fdff4e237a352aaa54279444e845203dda7920f`
- `tools/verify_audio_reader_supported_mode_setup.py`: `0f39b49c187419c7749513c4c17834ee19b8c8bd1ef28cbaf64aad467cef3437`
- `tools/verify_audio_stream_helpers.py`: `ace459b97783773ac5b80f5a685ee8d77adf47fc0e355b8aaa69afdcbc2d6e1e`
- `tools/build_full_game_inventory.py`: `5117124dd93b241da210544c2cd243e6da25259d31368860b424bedc5e75b506`
- `build/research/audio-reader-unsupported-mode-path-verification.json`: `af20872da3bed3d1b231ab4f71dcc05bfb73ac2f48bb76333226d4c570bcc3a6`
- `build/research/audio-reader-supported-mode-setup-verification.json`: `3578aef6ebac641758e848b3f9a2b3d1e661a5609d96bcc5cd44622bece2d24d`
- `build/research/audio-stream-helpers-verification.json`: `0c6339bd856c67efb47fd3003749d00b378d8d2476a2a6079eb5c9256d87ce2f`
- `build/research/audio_stream_helpers_candidates.elf`: `7f0ab4fefb0702ec13004778aaa1cae0f7c7553adaf3b94f34fa2cc7f0b37496`
- `build/original-build/original_build_manifest.json`: `544ee6bdfcab878f996aa6d8cccbb56ef0e5a746b916213294505d4f80da74ce`
- `research/FULL_GAME_PROGRESS.json`: `3ffc3377fc8f7d23d2f2b28ad57dda173b29cff3bd09a916f7fa96c68023d900`
- `research/MERGED_DECOMP_PROGRESS.json`: `4d419dd9038a320d6f118568ab753b55866c7bd6a057b1e6c81817a843cc74e3`

## Next work

Recover the command-read callback contract, header layout, and cursor updates
around `0x8007D560`, then implement and verify command handlers 0–19 and the
exception/error paths. Continue the high-impact CEnvironment renderer and
object-state work, terrain collision/movement, and all remaining game systems.
See `NEXT_STEPS.txt` for the live backlog.
