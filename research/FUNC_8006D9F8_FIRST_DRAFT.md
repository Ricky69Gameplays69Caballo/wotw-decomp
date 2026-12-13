# `func_8006D9F8` first draft

**Address:** `0x8006D9F8`  
**Length:** 536 bytes  
**Status:** first-draft C translation; not verified or built.

The routine first iterates over seven 16-byte event records. Each record
selects a geometry index and supplies a rotation vector; the selected
geometry object's `+0x2C` float is passed as the rotation scale. The resulting
3x3 rotation is copied into the geometry entry's padded matrix fields and the
object is submitted through `PSR_ClipAndAddObjectToRenderList`.

If event word `+0xE4` is zero, byte `+0xD5`/`+0xD6` controls a timed secondary
group. Mode 0 increments the byte timer and selects the three-object group
when the previous timer is in ranges 0–10, 15–20, or 23–38. After incrementing
past 40 it flips mode to 1 and stores elapsed game time plus a random delay
between 3 and 8 seconds (scaled by the frame-rate value) at `+0xCC`. Mode 1
resets the timer. The routine then submits either geometry indices `+0xD4`,
`+0xD1`, `+0xD3` or `+0xD0`, `+0xD2`.

The source is in `research/unverified_candidates.cpp`. Field meanings are
inferred from the offsets and use sites, and PowerPC floating-point behavior
has not been compared. No verifier, compiler, or build was run.
