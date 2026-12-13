# func_8009DAA0 draft — UNVERIFIED

An explicitly **UNVERIFIED** candidate for `func_8009DAA0` at `0x8009DAA0`
(828 bytes) is in `research/whole_routine_candidates.cpp`. It captures the
EXI select/unlock flow; command-byte timing cases (`0xF1`, `0xF2`, `0xF4`);
alarm cancellation/scheduling; command transfer; the extra `0x52` payload
transfer; sentinel handling; and async transfer setup through `func_8008F2E8`.

The dynamically calculated alarm delay and several helper calling
conventions are reconstructed from register flow but are not verified. No
build or execution was performed. Do not credit the inventory entry.
