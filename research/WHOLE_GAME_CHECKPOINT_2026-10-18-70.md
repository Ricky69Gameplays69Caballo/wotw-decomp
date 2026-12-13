# Whole-game decompilation checkpoint — audio command string and payload helpers

## Recovered routines

Added readable C++ for `func_8007DE68` (36 bytes at `0x8007DE68`) and `func_8007DE8C` (64 bytes at `0x8007DE8C`) in `research/audio_stream_helpers_candidates.cpp`. The first scans a zero-terminated byte string and forwards its length. The second copies payload bytes into the reader's internal buffer, writes the little-endian 16-bit command length and command ID 13, then dispatches the packet through the reader's callback. Two small naked PowerPC ABI shims expose the caller's context from `r31`; the behavior is implemented in C++.

The C copy implementation preserves the exact `func_8007D120` behavior, including its word-copy optimization, busy flag, forward-copy behavior for overlapping in-object buffers, and the one-iteration transfer when length is zero. The callback's defined arguments are packet pointer and byte count (`length + 8`).

## Differential evidence

`tools/verify_audio_stream_helpers.py` passed 119 paired original-DOL/candidate executions. It tests zero plus aligned/unaligned lengths (0, 1, 2, 3, 4, 5, 7, 8, 12, 15, 16, 31, 64, 255) at four address alignments for both entries, plus seven overlapping-buffer cases for the payload helper. It compares the reader memory including command header, copied buffer and busy flag; callback order and defined arguments; `r31`; and restored stack. The original side executes the DOL implementation, including DOL `func_8007D120`; callback is a paired logging `blr` sink. This does not test the audio hardware or callback backend.

## Build and inventory

The 114-source original-source relocatable build succeeded. Inventory rebuilt and integrated the hash-bound report: 2,379 functions; 1,358 verified; 269,800 total verified bytes; 249,384/771,668 game-specific bytes (32.3175%); 666 assembly fallbacks (490,320 bytes); 355 SDK/runtime routines (172,972 bytes). Both recovered routines are reported `RECONSTRUCTED_VERIFIED` and included in the current relocatable bundle. Reconciliation checked 13 inputs and passed.

The result is not a matching DOL; the legacy compiler remains unavailable. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; `BASELINE_MANIFEST.json` is unchanged. Whole-game recovery remains active and incomplete.

## Evidence hashes

- `research/audio_stream_helpers_candidates.cpp`: `8087486a4db34bd59a42b1ae24baacda36268f0d290a03b59646ef5472504f6d`
- `research/audio_stream_helpers_candidates.ld`: `205a2ad856a3057af6b471ec12284fd0c20f128517b1f0d6fbce49a11713f9f3`
- `tools/verify_audio_stream_helpers.py`: `ecfc9859b9ade4fde1f305216e5abff6779f5a93c5f6be92101a7ff395be41d1`
- `build/research/audio-stream-helpers-verification.json`: `2b2f0274a5190c2329edbab3d34789ab84bd45121e7a7df490a6a980ba4fa651`
- `build/research/audio_stream_helpers_candidates.elf`: `f14146ca9667bc37ec533173e8d13212b3f5bf4ee41224e6e5128bd490c6f4fc`
- `build/original-build/original_build_manifest.json`: `b56599704f92ebdacb2d779dd7494c0f3200a60defd90bc9c7a5c44642ef60ad`
- `research/FULL_GAME_PROGRESS.json`: `a19452c1d22b01e63eab1355bae387037022702fc5beff9b35139d36f1ac42a5`
- `research/MERGED_DECOMP_PROGRESS.json`: `0f24180f020c37e4802f54d168f03f4cd737bf6207049cb7488ee0588ed4ff06`

## Next work

Recover the surrounding audio command reader beginning near `0x8007D560`, then return to the high-impact CEnvironment renderer and object-state processor. Continue across the full executable without equating helper coverage or the relocatable build with whole-game completion. `NEXT_STEPS.txt` is updated.
