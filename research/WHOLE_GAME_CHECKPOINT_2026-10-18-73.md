# Whole-game decompilation checkpoint — audio reader mode path

## Recovered path

Added `AudioReaderUnsupportedModePath` to
`research/audio_stream_helpers_candidates.cpp`. It expresses the unsupported
mode early return observed at the entry of `func_8007D2FC`: store the requested
mode at reader offset `0x6CC`, clear `0x6D0`, and return 1. A small naked ABI
shim preserves the original path's observable stack behavior and its `r31`
result. Differential work caught that the original path leaves `r31` set to
`0x801E4B20`; the candidate reproduces this.

`tools/verify_audio_reader_unsupported_mode.py` passed 512 input modes other
than 2, 3, and 4. It compares the return value, the entire 0x800-byte reader
state, stack pointer, and `r31` against execution of the original DOL entry.
The report is hash-bound and integrated as `verified_path_segment` in the whole
game inventory. It grants no function or byte coverage. Accepted-mode setup,
the 20 command handlers, callbacks, exception flow, and hardware effects remain
unrecovered; `func_8007D2FC` remains an unverified assembly fallback.

The previous five audio helper routines were reverified after their shared
source changed: `tools/verify_audio_stream_helpers.py` passed 378 cases. This
keeps their evidence current.

## Build and whole-game status

`tools/build_original.py` succeeded with the 114-source relocatable bundle.
`tools/build_full_game_inventory.py` reports 2,381 routines, 1,361 verified,
270,176 verified code bytes, 249,760 / 771,668 game-specific bytes (32.3663%),
665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime routines (172,972
bytes). `tools/reconcile_decomp_progress.py` passed with 13 inputs. The path
increment does not change full-function counts or byte coverage. The relocatable
object is not a matching DOL, and no whole-game boot/play verification exists.

DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Evidence hashes

- `research/audio_command_parser_map.md`: `6b8472c1e1870c7aaad6f71b05e8c4e332891bb97af5bdb003d4555c48963012`
- `research/audio_stream_helpers_candidates.cpp`: `aa38159b5ea86335a192a2460f1b6960683b22f4a69eabe8acbd463607c2ceff`
- `research/audio_stream_helpers_candidates.ld`: `88e9da1969172ddebc2edf52f1ed82142067f88dfc6971f8495a8c2164064851`
- `tools/verify_audio_reader_unsupported_mode.py`: `df7c76a87eb8df08c39d3d035fdff4e237a352aaa54279444e845203dda7920f`
- `tools/build_full_game_inventory.py`: `54c6b90a2d0a26f75717dac2713ed1c58ac45728a6b057144d777d7458db01e4`
- `build/research/audio-reader-unsupported-mode-path-verification.json`: `0f2ad0845a70fda9bd9a95671bc5e278e2b594cee82e55da1de30fad1e80742f`
- `build/research/audio-stream-helpers-verification.json`: `0a66ee01b45960cc65f6633dd9b609435d1d1e3147c0c656b3b51aaf4d04a028`
- `build/research/audio_stream_helpers_candidates.elf`: `e092bac2da479fd35c9a63496cc0573a1255e5b811fe1ac27487a095f43f9466`
- `build/original-build/original_build_manifest.json`: `df87c1c3bd96c7f587c7b04b2576f9d48e22730bb8bc330cdb40a56616c22bdd`
- `research/FULL_GAME_PROGRESS.json`: `80ae1701a5099be80045c6b8b530c866270e14e16a8b5e0ac2a9e76d46d5a95d`
- `research/MERGED_DECOMP_PROGRESS.json`: `4d419dd9038a320d6f118568ab753b55866c7bd6a057b1e6c81817a843cc74e3`

## Next work

Continue with accepted modes 2 and 3: recover the configuration record and
setup callback contract, and compare the initialization path with controlled
callback/MMIO fixtures. Then recover command framing and table handlers, keeping
path evidence distinct from whole-function credit. Continue into the high
impact CEnvironment renderer and object-state routines and across all remaining
game systems. See `NEXT_STEPS.txt` for the current backlog.
