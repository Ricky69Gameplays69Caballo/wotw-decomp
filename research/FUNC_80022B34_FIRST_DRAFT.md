# `func_80022B34` first draft

**Address:** `0x80022B34`  
**Length:** 168 bytes  
**Status:** first-draft C translation; not verified or built.

The function reads two floats from absolute global addresses `0x801A5C08` and
`0x801A5C0C`, transforms each by `value * 0x800F240C + 0x800F2410`, converts
the result with the PowerPC `fctiwz` operation, stores the low byte at object
offsets `+0x138` and `+0x1C8`, sign-extends that byte, and uses it as a signed
offset from lookup table `0x80173DAC`. Each looked-up byte is passed to
`func_80010844` with child pointers `object+0xAC` and `object+0x13C`.

The translation uses `fmaf` for the observed fused multiply-add and explicit
32-bit address arithmetic for negative signed table indices. The names and
meaning of the parameter table and lookup table remain unknown. Source is in
`research/unverified_candidates.cpp`; no verifier, compiler, or build was
run.
