# func_8009E71C span draft — UNVERIFIED

The 420-byte inventory span beginning at `0x8009E71C` contains a getter and
two local CARD callbacks. Explicitly **UNVERIFIED** drafts were added to
`research/whole_routine_candidates.cpp`:

- `func_8009E71C_Unverified` returns the control block's current buffer pointer.
- `CARDReadBufferComplete_Unverified` rotates between the two 0x2000-byte
  buffers on nonnegative completion, then handles control-block and callback
  state.
- `CARDReadBufferAsyncComplete_Unverified` computes the byte range and starts
  `func_800A3AD8` with the shared completion callback; immediate errors go
  through the callback path.

The mapping of `func_8009E5F8`, its effects, and the helper's async contract are
still based on the local assembly call flow. Nothing was built or verified.
Do not credit the inventory entry.
