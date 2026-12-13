# `func_800B8524` first draft — UNVERIFIED

Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Address: `0x800B8524`  
Assembly span: 632 bytes, ending at `0x800B879C`  
Reference: `asm/text_0x800a3b3c.s`

This draft translates the projection-parameter cache and matrix setup. It saves supplied parameters except in mode 2, where it reloads the cached values; calculates mode-dependent projection factors; writes the global projection matrix; applies mode-specific scaling/handedness state; transposes and exports the matrix; and calls the viewport setup routine.

The semantic names for modes and flags, floating-point operation order, matrix service side effects, and any hardware-dependent behavior are provisional. The routine contains divisions and uses global constants; the draft has not been checked against the original execution.

**Status: UNVERIFIED.** No verifier, compiler, build, emulator, or runtime was run.
