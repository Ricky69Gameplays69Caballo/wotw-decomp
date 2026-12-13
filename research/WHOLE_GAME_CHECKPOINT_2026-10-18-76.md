# Whole-game decompilation checkpoint — audio opcode 3/4 paths

## Audio parser recovery

Added C candidates for opcode 3 (`0x8007D748`) and opcode 4 (`0x8007D7E4`) in
`research/audio_stream_helpers_candidates.cpp`. Opcode 3 copies staged payload
to the encoded destination, then invokes flush and invalidate on that range
before submitting an 8-byte header. Its apparent ARAM-range shortcut compares
the fixed staging pointer `reader + 0x708`, so it cannot match the ARAM window
when the reader is at `0x801E4B20`.

Opcode 4 caps payload length at `0x8000`, takes a header-only path when the
flag is clear and the encoded source is in `0xE0000000..0xE0003FFF`, otherwise
copies to staging and conditionally flushes the source range when the flag is
set. Its `0xAA` fill is guarded by a failed copy return; the recovered copy
helper returns 1, so this branch is not exercised by the mapped-RAM fixture.

`tools/verify_audio_reader_aram_cache_paths.py` passes 156 paired DOL cases
covering 13 lengths, six offsets, alignment changes, zero length, flag states,
and the opcode-4 cap. It compares complete reader memory and cache/submit call
arguments. The fixture covers mapped-RAM transfers; ARAM-resident accesses and
the copy-failure fill branch remain unverified. Path evidence grants no full
function or byte credit. The parent `func_8007D2FC` is still 2,112-byte
assembly fallback.

After the shared candidate source changed, all audio verifiers passed:

- payload-copy helpers: 378 cases;
- unsupported-mode return: 512;
- mode-2/mode-3 setup: 108;
- empty-opcode dispatch: 30;
- opcode-1/2 payload handlers: 224;
- opcode-3/4 mapped-RAM paths: 156.

The parser behavior map is at `research/audio_command_parser_map.md`.

## Build and whole-game status

`tools/build_original.py` succeeded with the 114-module relocatable source
bundle. `tools/build_full_game_inventory.py` reports 2,381 functions, 1,361
verified, 270,176 verified code bytes, 249,760 / 771,668 game-specific bytes
(32.3663%), 665 assembly fallbacks (489,944 bytes), and 355 SDK/runtime
functions (172,972 bytes). Reconciliation passed all 13 inputs. The artifact
is not a matching DOL; whole-game boot/play verification remains unavailable.

The pristine DOL remains unchanged at SHA-1
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next work

Continue audio recovery with opcode-4 ARAM-source and controlled copy-failure
fixtures, then the remaining parser error/status routes and handlers. Resume
`RenderObjects__12CEnvironment` and `func_80031FBC`, then terrain collision,
movement, combat, battle lifecycle, frontend, audio/runtime and executable
data/layout work. See `NEXT_STEPS.txt` for the active whole-game backlog.
