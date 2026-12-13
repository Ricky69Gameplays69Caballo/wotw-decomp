# Hard routines â€” left for later

Routines that are still assembly fallbacks and need more than a simple verified candidate. Each entry says why it is on the list. Easy routines are being done first.

## Skipped (attempted or assessed, too hard for now)

| Routine | Size | Why it is hard |
|---|---|---|
| `func_800ACA90` | 128 B | Single-precision argument reduction: inspects float bit patterns, calls `func_80081760` and `func_800ACB10` with float arguments, depends on exact single-precision comparisons and rounding. |
| `func_8008BC40` | 112 B | HID0 writes through SPR `0x3f0`, timebase spin, DI MMIO writes, and an unconditional spin loop (hardware hang routine). |
| `func_800BBD28` | 196 B | Fog wrapper around `GXSetFog`. When the flag at `0x801F9210` is zero it passes a GX color read from the stack word at `r1+0xC`, which the routine never writes. That is an uninitialized read: a C candidate has no defined value to reproduce, so the flag-zero path cannot be verified exactly. The flag-set path is well defined and could be verified separately if a split is wanted. |
| `func_800BBF20` | 192 B | Per-element float update built from `fmadds` (fused multiply-add) chains and a `0x7FC00000` NaN store. Exact matching needs a verified fused single-precision model (see `func_800816B4`). |
| `func_8007EB64` (FPU context restore) and `func_8007EC8C` (FPU context save) | 296 B / 300 B | Load and store all 32 FPRs at offsets 0x90 to 0x188 from a context record, with `mtfsf` FPSCR restore, `mfspr` HID2 checks and paired-single `psq_l` loads on the paired-single path. Needs a paired-single and FPSCR model in the harness (same kind of context-frame modelling as `ExternalInterruptHandler`). |
| `func_800BB9E4` | 308 B | Paired-single (`psq_l`/`psq_st`) vertex blend loop with `fmadds`/`fsubs`. Needs the same paired-single model as the FPU context routines. |
| `func_800815C8` | 236 B | Sibling of `func_800816B4`: fused `fmadds`/`fmsubs` polynomial chains with a `fctiwz` range check. Same fused single-precision model is needed. |
| `func_800816B4` | 172 B | Single-precision sine approximation: a fused polynomial (`fmadds`/`fmsubs`) whose single-rounding behaviour depends on the compiled fused-multiply-add form, plus an `fctiwz` range check that selects the branch. Matching it exactly needs a verified fused single-precision model first. |

## Deferred (need new infrastructure first)

| Routine | Size | What is missing |
|---|---|---|
| `func_800CB8E4` | 88 B | DSP / AI hardware modelling. |
| `func_800B6178` | 76 B | Varargs prologue (`va_list` spill); needs a varargs convention in the verifier. |
| `func_800BAAA4` | 84 B | Stack-argument convention (arguments beyond r10). |
| `func_800C9198` | 60 B | `OSPanic`-style routine whose argument is derived from LR. |
| `func_8007EDB8` | 56 B | Returns its value in `r12`, not `r3`; needs an ABI adapter or an inventory exception for `r12` returns. Logic is simple. |
| `ExternalInterruptHandler` | 80 B | Exception-entry code: saves and restores the whole machine context. Needs a context-frame model. |

## Needs a descriptor model first

| Routine | Size | Why it is hard |
|---|---|---|
| `func_800C8434` | 136 B | Builds a stack-resident descriptor array (pointers to stack locals) and passes it to the generic dispatcher `func_800C967C`; verification needs that dispatcher's descriptor format and stack-pointer normalization. |
| `func_800C967C` (partial path map, checkpoint 389 notes) | ~0x350+ B (dispatcher) | Mapped so far: entry returns -1 when the object's state at +0x0C has bit 0x8 set and `func_800C99F8` returns nonzero; the descriptor pairs are walked at `arg2`+0 (length at +4, pointer at +0, 8-byte entries, zero lengths skipped); the mode bits in the halfword at +0x0C select: bit 0x2 (copy path via `func_800C9264` with 0x400 chunking and `func_800C7CD0` on completion), bit 0x1 (a second path to 0x800C987C), and a callback path that calls the pointer at +0x24 with `blrl`. Still unmapped: the path from 0x800C987C onward, the `func_800C7CD0` and `func_800C99F8` results, and the -1/return conventions at 0x800C99D4 and 0x800C99E4. Needs scripted helpers and a full path table before a candidate can be verified. | Stream dispatcher: walks a descriptor list (pairs of length and callback), calls a callback loaded from the object with `blrl`, copies at most 0x400 bytes per step, updates the remaining count, and has several further state paths (it continues past 0x99D4). A verifier needs the full path map and scripted callback results before any routine using it can be verified. |

| `func_800BEE84` | 144 B | Recursive tree walk: calls itself through its absolute address and calls `func_800BEAA8` on a leaf. A candidate that recurses by absolute address would execute the DOL copy in the recursive step, so the verifier could not check the candidate. Needs a recursion model (intercept the self-call with the candidate's own address mapping). |

## Sizing problems (fix inventory first, then re-check)

| Routine | Listed size | Real code |
|---|---|---|
| `func_8008C36C` | 128 B | ~32 B wrapper; span runs into unlabeled local blocks. |
| `func_800CDA54` | 128 B | ~32 B wrapper; span runs into unlabeled local blocks. |
| `func_80088140` | 204 B listed | Real routine is about 0x2C bytes (indirect `blrl` through the global at 0x801843A4). The 204-byte span also covers `func_8008816C` and `lbl_800881A0` (which contains a `memset` and the 0x801ED5C8 setup). Verifying the first routine alone would leave the listed size overstated, so fix the inventory's span before claiming it. RESOLVED at checkpoint 429: all three routines in the span (thunk, func_8008816C, 0x800881A0) are now verified together by tools/verify_whole_routine_func_80088140.py (288 comparisons), so the span is fully backed; the inventory now lists them as func_80088140 (44 B), func_8008816C (52 B) and func_800881A0 (108 B), all verified. |
| 48 local `lbl_` blocks | (absorbed) | Only 3 are confirmed as stored function pointers in the DOL (`lbl_80090070`, `lbl_800904FC`, `lbl_800A38BC`); the other 45 are unconfirmed. |

## Notes

- Routines in the SDK address range (`__*`, `OS*`, `DB*`, `DSP*`, `GX*`, `DC*`, `sce*`) are counted separately and are not on this list.
- Stale older verification suites whose source files are gone are excluded; see checkpoint 359.
