# Original music and the PC audio adapter

Normal menu/arena music is now decoded from the local GameCube disc's original
HMG1/DSP data. The output is streamed through a Windows PCM adapter. Original
sound effects, voices/commentary, victory/unlock stings, beat-quantized changes,
fades, console resampling and the complete original mixer remain separate work.

## Source associations

The original `LoadAndInitMusic__6CAudiob` at `0x8007AEE0` chooses table entry 0
for frontend music. For an arena it reads frontend byte `+0x5BD`, looks up the
byte table at `0x80183618`, then chooses one of the 40-byte filenames starting at
`0x8018374B`. This is executed in the PPC verifier, rather than inferred from
filenames or listening. DOL SHA1 is
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab` (GTJE5L USA rev0).

| Context | Original bank/header stem | Export index |
|---|---|---:|
| Frontend | CottClub | 0 |
| 0: A Fridge Too Far | Kitchen | 5 |
| 1: Haunted Mouse | Ghost | 3 |
| 2: Scrap Valley | Scrap | 9 |
| 3: All Hands on Deck | Nautical | 8 |
| 4: Cabin Fever | LogCabin | 1 |
| 5: Medieval Menace | banquet | 7 |
| 6: PAWS | Island | 4 |
| 7: Towering Infernal | CottClub | 0 |
| 8: Franken-Tom | Lab | 6 |
| 9: The Fast and the Furry-ous | ExTrain | 2 |
| 10: Rumble in the Jungle | Boxing | 11 |
| 11: Market Menace | Italy | 10 |
| 12: Fire and Brimstone | Hell | 12 |

The disc also has `Vocal.gmh/.gmb`; no association for it is guessed. The disc's
audio inventory is recorded in `build/research/game-audio-export.json` using
`game/files.txt`. It includes the main music pairs, Win/Unlock headers, frontend
sound banks, generic/commentary banks, twelve character banks, and level banks.
Only `AUDMUSIC` is extracted for this increment. Unextracted effects-bank sizes
are explicitly null in the inventory.

## HMG1 and original block/cue handling

`AUDMUSIC/HMFILES/*.gmh` begins with `HMG\x01`. Big-endian header words give the
record count, cue count, record offset, and cue offset. Each 200-byte record has
two 96-byte Nintendo DSP headers after its first eight bytes. Each 12-byte cue
contains a record id, bank start offset and bank end offset. The record id also
controls the original beat/transition arithmetic; it is not an instruction to
reset decoder history on each cue.

The original initializer `0x800C1734` chooses the first cue's DSP pair. Subsequent
cue transitions keep coefficients and sample histories. The bank is read in
`0x8000`-byte disc blocks (`0x800C1E2C`). `0x800C2244` scans backward in eight-byte
steps for the last frame whose first two bytes are both nonzero, retaining the
DVD byte count for an entirely zero block. `0x800C1FE0` splits its valid data at
`align32(valid/2)`. Some channel spans contain a partial final DSP frame; the PC
decoder emits the available sample nibbles within that span. Original scanner
and transfer alignment arithmetic are independently executed by the verifier.

The 268-byte original initializer at `0x800C1734` is reconstructed as
`research/func_800C1734_candidates.cpp` and integrated into the relocatable
original-source build. Its differential report exercises 128 cue records and
checks both voice setups, allocator arguments, audio globals, unchanged cue
data, stack/SDA and callee-saved registers. The OS-backed allocator at
`0x800C1A10` is intercepted identically in the original and candidate runs;
the original voice-parameter and configuration helpers execute from the DOL.

The adjacent 152-byte `func_800C51CC` voice-record reset and 84-byte
`func_800C1840` two-voice teardown are also reconstructed in that source module.
The reset helper passes 512 differential cases across all byte-sized preserve
values and randomized full voice records. The teardown passes 256 complete DOL
comparisons, including helper call order, arguments, pointer-clear timing, both
voice records, and final audio globals. Together these recover the initializer,
voice reset and voice teardown path; the OS audio allocator remains a test
double in initializer fixtures.

The 112-byte shutdown state reset at `0x800C191C` is also verified for 512
randomized full-state fixtures. It clears the original runtime fields, restores
the error sentinel to `-1`, and leaves adjacent bytes unchanged.

The 116-byte block-length scanner at `0x800C2244` is reconstructed as
`research/audio_block_scan_candidates.cpp`. Its 8,451 whole-function DOL cases
exhaust all 4,095 aligned frame positions in both alternating DMA slots, plus
empty blocks, malformed one-byte markers, precedence and randomized records.
The verifier checks the retained DVD byte count when a block contains no valid
frame, selected-buffer behavior, unchanged buffers/globals and ABI state.

The adjacent stereo transfer path is reconstructed in
`research/audio_dma_candidates.cpp`: the 340-byte `func_800C1FE0` derives
32-byte-aligned half-buffer spans, flushes and marks each source range, posts two
ARQ requests with the proper queue, destination and completion callback, then
sets the channel busy flag. Its 640 whole-function DOL comparisons exercise
both alternating stereo slots, boundary and randomized lengths, complete
transfer argument traces, global memory and ABI state. The two local callback
bodies at `0x800C2134` and `0x800C2138` are independently verified: the first
is an exact four-byte instruction match; the second passes 512 comparisons of
channel completion state, transition side effects and its call into the already
verified `func_800C21AC`. OS cache/ARQ services and queue allocation are
identically intercepted. This validates the submission logic and callback
state transitions, not hardware DMA completion or audible output.

The upstream `func_800C1E2C` block reader and local completion callback at
`0x800C1F8C` are reconstructed in
`research/audio_reader_dma_candidates.cpp`. The 352-byte reader selects the
cue span, rounds the final block up to a 32-byte boundary, toggles the two
buffers, updates the pending-byte state and queues `DVDReadAsyncPrio`. Its 512
whole-function comparisons cover success and failure responses, cue/block
edges, both buffers, diagnostics, the callback pointer and the first-block
completion handoff. The 84-byte callback passes 320 comparisons for error and
successful-read paths, including the composed original scanner and stereo DMA
submission routine. DVD, logging, cache/ARQ and the SDA completion callback are
intercepted identically in both machines. These tests establish control flow and
state behavior; they do not emulate disc hardware or claim audible playback.

The original cue list is followed in order. Identical repeated cue patterns
(e.g. 28 identical entries) are stored as their minimal audible period. Island
has nine ordered cues over four records; it retains that complete order.

The exporter decodes one initial-history period, then a warm-history period.
It verifies that both period endings have identical final DSP histories. The
portable loop begins at the second period, making subsequent wraps repeatable
without resetting histories to zero or introducing a cold-decoder restart.

One original Island source location, bank block `0xF8000` plus `0x7868`, has
predictor byte `0xF8`. It appears eight times across the exported cue order and
two periods. The decoder follows the independent vgmstream implementation's
explicit coefficient-index clamp to 7, and reports that count. Exact console
behavior for this malformed source frame is not claimed. The primary reference
is the pinned [vgmstream Nintendo DSP decoder](https://github.com/vgmstream/vgmstream/blob/7c520e8f9b078dfde2f84f1b5bcbad0c6c415806/src/coding/ngc_dsp_decoder.c),
SHA256 `4b8f82b923b8619843414ce9aec606ec0ec84cd8439aa73e05f1e593d53c1624`.
Its complete `decode_ngc_dsp` function is compiled unchanged for verification;
it is not linked into the game.

## Export and runtime

`tools/export_game_audio.py --zig PATH` builds a private helper under
`build/research/audio/` and exports ignored assets under
`game/assets/files/AUDMUSIC/PC/`:

- `music_00.wga` through `music_12.wga`: `WGA1` plus stereo 16-bit little-endian
  PCM. The 48-byte big-endian metadata contains total bytes, rate, channels,
  frames, loop start/end, original GMH byte count/CRC, original GMB byte
  count/CRC, and PCM CRC.
- `music_index.bin`: `WGI1`, 144 bytes, with the DOL SHA1, original menu/arena
  associations, thirteen portable-file CRCs and an index CRC.

`--extract` extracts `AUDMUSIC` from the configured local RVZ before exporting.
Exact source GMH/GMB hashes, export hashes, code hashes, sizes and decoding
metadata are recorded in `build/research/game-audio-export.json`. Assets stay in
the primary workspace and the already ignored `game/` directory.

`load_game_music(root, context, pcm, error)` accepts -1 for frontend or 0..12 for
an arena. It validates the source index, loop/rate/size and PCM/file CRCs with
bounded memory. PCM is read in bounded buffers while mixing; the long Island
arrangement is not loaded into memory as one large sample vector.

`MusicVoice` provides independent deterministic start, restart, stop, pause,
volume and sample position. `mix_game_music` produces identical output whether
requests are combined or divided into smaller buffers. Muting emits zero
samples while preserving musical time. Pausing emits zero samples and freezes
the sample cursor. Gain is software multiplication using the existing music
volume in [0,1], not a system/device-volume setting.

`GameAudio` wraps that mixer in a Windows worker and three bounded waveOut
buffers. `play(root, context, volume, error)`, `volume`, `pause`, `stop` and
`available` are the frontend/arena integration boundary. winmm is loaded
dynamically, so no new static linker library is required. Completed headers are
unprepared before replacing PCM buffer storage. Stop joins the worker before
reset/unprepare/close. Missing audio hardware gives a silent nonfatal result;
missing/corrupt assets are reported without changing game simulation. No system
audio settings are changed.

## Verification

`tools/verify_game_audio.py --native-exe build/pc/wotw_core.exe --zig PATH` binds
its report to the current successful build manifest. It checks:

- Fourteen executed original context choices, 45 original padded-block scans,
  and five original stereo split cases with platform transfers intercepted.
- All **415,393,136 PCM samples** across the thirteen exports against the pinned
  unmodified independent DSP decode function, including source histories,
  partial frames, full cue order, warm loop and malformed-predictor count.
- Twenty-five native context/mixer checks: loop edges, buffer partition,
  software gain, mute, pause/resume, stop/restart, and bounded state failures.
- Disposable malformed index, PCM, source binding, loop and CLI fixtures.
- A real Windows open/pause/resume/stop/close lifecycle at **zero PCM gain**.
  No audible playback or global volume change occurs in validation.
- On the full native executable, `--quick-music-routing-test ROOT PNG` exercises
  the actual menu, all thirteen arenas, pause/resume and return to selection at
  zero gain; its 53 checks and screenshot are source-bound to the frontend,
  core, Quick screen and arena integration files.

Reports are `build/pc/game-audio-verification.json` for the full game, or
`build/research/audio/verification.json` when explicitly using `--module-exe`
for the isolated helper. Isolated verification makes no frontend-routing claim.
