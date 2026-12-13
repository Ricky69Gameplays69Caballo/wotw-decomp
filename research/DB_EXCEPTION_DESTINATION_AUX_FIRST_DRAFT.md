# __DBExceptionDestinationAux draft — UNVERIFIED

Static reconstruction of `__DBExceptionDestinationAux` at `0x80092838` (72
bytes) is in `research/whole_routine_candidates.cpp` under the clearly marked
`__DBExceptionDestinationAux_Unverified` name.

The routine reads the word at absolute address `0xC0`, reports the token using
the format string at `0x80185E98`, forms the cached context pointer by adding
`0x80000000`, calls `OSDumpContext` (`0x8008A640`), and calls `PPCHalt`
(`0x80088400`). This sequence follows the disassembly at
`asm/text_0x80079644.s`.

This is **UNVERIFIED**. It has not been built, executed, or compared against
the original. The inventory is unchanged.
