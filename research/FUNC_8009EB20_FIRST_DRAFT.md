# func_8009EB20 span draft — UNVERIFIED

The 416-byte inventory span beginning at `0x8009EB20` contains a current-page
getter and two local CARD completion callbacks. Explicitly **UNVERIFIED**
drafts are in `research/whole_routine_candidates.cpp`:

- `func_8009EB20_Unverified` returns the word at control-block offset `0x84`.
- `CARDWriteBufferComplete_Unverified` rotates between `+0x2000` and `+0x4000`
  pages on successful completion, copies one 0x2000-byte page, then handles
  control-block and callback completion.
- `CARDWriteBufferAsyncComplete_Unverified` computes a byte offset and
  requests the next transfer through `func_800A3AD8` with the shared callback.

These drafts mirror static assembly flow only. Helper effects and callback
semantics remain unverified; no build or verifier was run. Do not credit the
inventory entry.
