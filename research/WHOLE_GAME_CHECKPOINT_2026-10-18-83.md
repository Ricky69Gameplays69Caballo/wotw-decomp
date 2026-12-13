# Whole-game decompilation checkpoint — audio opcode 6

## Recovery increment

Added `AudioReaderOpcode6DoubleSubmitPath` for the DOL span
`0x8007D678..0x8007D6B4`. It submits the current command header at `reader+0x700`
with length 8, submits the fixed status response at `0x80183B10` with length 8,
then clears `reader+0x6BC`. Both submit results are ignored by the path.

`tools/verify_audio_reader_opcode6.py` passes nine differential cases covering
all ordered pairs of callback results `{0, 1, 0xFFFFFFFF}`. It checks callback
order and arguments, the full reader state, stack restoration, and r31 against
the pristine DOL. The submit callback is a paired dependency double. This is
path-only evidence and adds no function or byte credit; `func_8007D2FC` remains
a 2,112-byte assembly fallback.

## Verification and whole-game status

- Opcode-6 report: `build/research/audio-reader-opcode6-verification.json`,
  9 cases, DOL SHA-1 `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`, source/verifier/
  harness/ELF hashes bound in the report.
- Refreshed audio suites pass: unsupported mode 512; mode-2/3 setup 108;
  command dispatch/errors 50; opcode-1/2 payload 224; opcode-3/4 ARAM/cache/
  failure 176; opcode-6 double-submit 9; stream helpers 378.
- `tools/build_original.py` succeeds with 115 source modules, producing a
  relocatable object. It is not a matching DOL; no whole-game boot/play run.
- Inventory: 2,381 functions; 1,361 verified; 270,176 code bytes (32.3663% of
  771,668 game-specific bytes); 665 assembly fallbacks / 489,944 bytes; 355
  SDK/runtime functions / 172,972 bytes. Reconciliation checks 13 inputs.
- `BASELINE_MANIFEST.json` SHA-256 remains
  `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Changed files in this increment

- Modified `research/audio_stream_helpers_candidates.cpp` and
  `research/audio_stream_helpers_candidates.ld`.
- Added `tools/verify_audio_reader_opcode6.py`.
- Modified `tools/build_full_game_inventory.py`; updated
  `research/audio_command_parser_map.md`, `NEXT_STEPS.txt`, and
  `WORKSPACE_STATUS.txt`.
- Regenerated `research/FULL_GAME_PROGRESS.json/.md`,
  `research/MERGED_DECOMP_PROGRESS.json/.md`, the original-source relocatable
  build artifacts, and affected audio verification reports under `build/`.
- Added this checkpoint. Preserved `baserom.dol` and
  `BASELINE_MANIFEST.json`.

## Next whole-game work

Recover opcode 5's completion/restore path and opcode 8's data serialization,
then handlers 11, 12, and 14–19 with the caller-owned state they depend on.
Continue the real read callback and command header contract. Keep CEnvironment
subobjects/shadows, `func_80031FBC`, terrain collision/movement, and other game
systems in the active whole-game backlog; continue separating readable recovery
from matching-DOL progress.
