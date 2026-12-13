# Audio command reader/parser map

Target: `func_8007D2FC`, DOL address `0x8007D2FC`, size `0x840` (2,112 bytes).
Source of instruction evidence: `asm/text_0x80079644.s`. DOL data evidence was
read with `tools/dol.py` from the baseline image whose SHA-1 is
`a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

This is an analysis map, not a complete recovered C implementation. The
unsupported-mode early-return path, accepted mode-2/mode-3 setup path, empty
opcode loop, and opcode-1/2 payload handlers have separate C candidates. Opcode
3/4 also have separate candidates for mapped-RAM transfer paths. Their
hash-bound DOL comparisons are in
`tools/verify_audio_reader_unsupported_mode.py` (512 cases),
`tools/verify_audio_reader_supported_mode_setup.py` (108 cases),
`tools/verify_audio_reader_empty_opcode_path.py` (50 cases: five empty handlers,
reader-status errors, invalid opcode diagnostics, count clamping/subtraction,
and both diagnostic routes), and
`tools/verify_audio_reader_payload_handlers.py` (224 cases), and
`tools/verify_audio_reader_aram_cache_paths.py` (176 cases). Setup, submit,
cache operations, and the forced copy-failure return use paired dependency
doubles. Opcode 3 destination and opcode 4 source paths include explicitly
mapped ARAM-window fixtures; opcode 4's `0xAA` staging fill is tested after a
paired forced copy failure. The fill path validates handler behavior after that
return, not the hardware exception mechanism that causes failure on-console.
These paths grant no routine or byte credit; the containing routine remains
assembly-backed and unverified.

## Reader state

The routine uses `0x801E4B20` as an implicit `r31` reader/context object.
Offsets directly observed in the routine and its handlers:

| Offset | Observed use |
| --- | --- |
| `0x694` | copied 28-byte callback/config block; first word is called during setup |
| `0x69C` | callback returning a byte/count while the reader waits for data |
| `0x6A0` | callback invoked with `reader + 0x700`; returns command-read status |
| `0x6A4` | callback invoked to submit command buffers |
| `0x6A8` | setup callback, called with no arguments |
| `0x6B0` | callback/config word copied in the 28-byte block |
| `0x6B4` | bytes/count returned by the read callback |
| `0x6B8` | clamped read count; no greater than `0x8008` |
| `0x6BC` | parser/exception completion flag; handlers set or clear it |
| `0x6C0`, `0x6C4` | written by the paired audio OSContext callback in `func_8007D1A8` |
| `0x6CC` | input mode passed in `r3` |
| `0x6D0` | mode-4/diagnostic flag |
| `0x6D4` | set by a small local handler |
| `0x700` | 8-byte command header passed to submit callbacks |
| `0x702` | byte-swapped command payload length field (16-bit accesses) |
| `0x704` | byte-swapped offset/source field (32-bit accesses) |
| `0x708` | payload and command-specific temporary area |
| `0x70C` onward | serialized chain/output area for command handlers |

Address `0x80183AC0` contains the handler table. The corresponding index is
the first byte of the command header (`reader[0x700]`). The parser rejects
indices `>= 0x14`; a second check rejects a received command whose first byte
is `>= 0x14`.

## DOL command table

The 20 big-endian table entries at `0x80183AC0` are:

| Opcode | Handler address | Instruction-level interpretation |
| ---: | --- | --- |
| 0 | `0x8007D674` | empty handler |
| 1 | `0x8007D6B8` | copy staged bytes from `+0x708` to the reader-relative address in `+0x704`; submit the 8-byte header |
| 2 | `0x8007D6F8` | copy bytes from the reader-relative address in `+0x704` into `+0x708`; submit header plus payload length |
| 3 | `0x8007D748` | copy staged bytes from `+0x708` to the address in `+0x704`; flush and invalidate destination cache ranges, then submit 8-byte header; the nominal ARAM-range test actually compares the fixed staging pointer |
| 4 | `0x8007D7E4` | cap length at `0x8000`; if the source is in `0xE0000000..0xE0003FFF` and the flag is clear, set payload length to zero and submit header only; otherwise copy into staging, optionally flush source cache when the flag is set, then submit header plus length; failed-copy fill writes `0xAA` |
| 5 | `0x8007DCB4` | common audio/DSP context restore and reader completion path |
| 6 | `0x8007D678` | read/submit two 8-byte commands; clear completion flag |
| 7 | `0x8007D674` | empty handler |
| 8 | `0x8007D8D4` | command-specific data copy/submit path; needs detailed type recovery |
| 9 | `0x8007D674` | empty handler |
| 10 | `0x8007D674` | empty handler |
| 11 | `0x8007D91C` | serialize up to 64 linked records from `0x800030C8`; submit resulting buffer |
| 12 | `0x8007D9BC` | serialize up to 64 records from `0x800000DC`, including two linked sublists; submit |
| 13 | `0x8007D674` | empty handler |
| 14 | `0x8007DC84` | update saved reader offset and stop audio/DSP-side activity |
| 15 | `0x8007DAE4` | writes DSP MMIO then spins indefinitely (fatal/halt path) |
| 16 | `0x8007DB00` | clear global `0x80183A4C` |
| 17 | `0x8007DB14` | build/submit a serial status response |
| 18 | `0x8007DB68` | configure DSP DMA, copy DSP structure/data, submit command |
| 19 | `0x8007DC2C` | process command byte through `func_80080E08`, update saved DSP state, submit |

Table values were read directly from the pristine DOL; exact bytes (20 entries)
are `8007d6748007d6b88007d6f88007d7488007d7e48007dcb48007d6788007d6748007d8d48007d6748007d6748007d91c8007d9bc8007d6748007dc848007dae48007db008007db148007db688007dc2c`.

## Dispatcher flow and unresolved evidence

At entry, the routine stores the mode at `+0x6CC`, clears `+0x6D0`, and accepts
modes 2 and 3 into initialization. Mode 4 sets the diagnostic flag, patches two
audio routines at `0x80090C8C` and `0x80090C1C`, and calls `func_80080D6C` using
the OS-provided vector value. Other modes return 1 immediately.

Initialization copies 28 bytes from the mode-selected config, clears state,
installs the `func_8007D1A8` exception callback, invokes setup callbacks, builds
DSP flags from globals at `0x80183A38`, `0x80183A3C`, and `0x80183A40`, calls
`func_8007E87C`, then waits for DSP progress. It flushes and invalidates several
fixed-size audio buffers before returning.

The external callback contracts, command-8 payload structure, `+0x708` command
layouts, and exact interactions of command 19 with DSP state remain unverified.
In particular, the routine includes MMIO, cache operations, indirect callbacks,
an exception callback and a deliberate infinite loop; any C recovery must model
those explicitly and compare all externally visible state. This map does not
credit partial local-handler observations as whole-function coverage.

The bounded count/read/dispatch candidate additionally verifies raw count
clamping to `0x8008`, subtraction of the clamped count only after a successful
command-read callback, nonzero callback-status handling, and invalid command
indices `0x14`, `0x7F`, and `0xFF`. With `+0x6D0 == 0`, both error classes route
to `OSReport` with their respective original message pointer; with the flag
nonzero, they route to `func_8007DE68`. The verifier pairs these sinks and checks
their arguments, reader state, and dispatch flag. It does not reconstruct the
actual read callback implementation or the message-rendering side effects.

Opcode 6 (`0x8007D678..0x8007D6B4`) has a separate path candidate and nine
paired DOL cases. It submits `reader+0x700` and then the fixed response at
`0x80183B10`, both with length 8, and clears `reader+0x6BC`. All nine ordered
pairs of callback results from `{0, 1, 0xFFFFFFFF}` leave that sequence/state
unchanged. The submit callback is a paired double; this does not recover the
actual consumer of the status response or the full parser state machine.

Opcode 5 enters a restore routine at local label `0x8007DCB4`. Its bounded
preamble checks `reader+0x6CC`; mode 3 writes `0x1000` to MMIO `0xCC003000`,
then it clears `reader+0x6BC` and calls `func_8007DECC` followed by
`func_8007DF10`. Five paired DOL cases cover modes 0, 2, 3, 4, and
`0xFFFFFFFF`, including the MMIO write and helper order. Both context helpers
are paired call sinks. The candidate stops at `0x8007DCDC` before saved CR/LR/
GPR restoration and the final RFI, so it does not recover the interrupt-return
sequence or the full restore path.

Opcode 8 at `0x8007D8D4` copies the completion word from `reader+0x6BC` to
`reader+0x708`, stores the saved offset from `reader+0x6D4` in little-endian
order at `reader+0x704`, writes the four-byte payload length at `reader+0x702`,
and submits the 12-byte command. Three paired DOL cases cover submit returns
0, 1, and `0xFFFFFFFF`; the nonzero original return is stopped at the parser
loop entry after verifying the same serialized state. The submit callback and
loop entry are paired sinks, so this is bounded handler-path evidence rather
than full parser or consumer recovery.

Opcode 11 at `0x8007D91C` walks the linked list rooted at `0x800030C8`, capped
at 64 records. Each record contributes four little-endian words: its address,
the word at `+0`, and the words at `+0x14` and `+0x18`; the next record is at
`+4`. The handler writes the record count at `reader+0x708`, computes and
stores the payload length with a 32-bit byte-reversed store at `reader+0x702`,
then submits header plus payload. Four paired DOL cases cover an empty list,
one record, multiple records with nonzero callback status, and the 64-record
cap. Submit and parser-loop destinations are paired sinks; this remains path
evidence, not recovery of the full command loop or consumer.

Opcode 12 at `0x8007D9BC` walks the global list at `0x800000DC`, capped at 64
top-level records. Each record contributes its address and six words at
`+0x2C8..+0x2D8`, plus the word at `+0x2F0`; it then serializes pointer lists
from `+0x2E8` following `+0x2E0`, and from `+0x2F4` following `+0x10`. The two
list counts are stored at record offsets 28 and 32, with list pointers after
the seven fixed words and two count words. The top-level count and 16-bit payload
length go in the command header before submit. Four paired DOL cases cover
empty, single, multi-record/nested-list, and 64-record inputs. This is path
evidence; submit service and nonzero parser-loop destination remain paired
sinks.

Opcode 14 at `0x8007DC84` reads the byte-reversed offset at `reader+0x704`,
stores it at `reader+0x370`, clears MSR bit `0x8000`, writes zero to
`0xCC003004` and halfword zero to `0xCC002002`, then falls through to the
opcode-5 restore entry. Four DOL cases compare reader state, resulting MSR and
ordered MMIO writes, then stop at the restore entry. The full interrupt return
and later restore side effects are outside this candidate.

The shared helper `func_8007DECC` is now reconstructed as a complete 68-byte
C routine. It restores HID2 (`0x398`), HID1 (`0x3F1`), HID0 (`0x3F0`), SPR
`0x3F5`, CTR, XER, SRR0, and SRR1 from the saved reader context. Sixteen
randomized DOL cases compare all eight special-register writes and values in
order, plus context memory, stack, r31, CTR, and XER. This function receives
whole-routine credit. The following `func_8007DF10` helper remains assembly-
backed because it restores FPU/paired-single state and branches on HID2.

`func_8007DF10` now has a bounded candidate through its 32 FPR loads at
`0x8007E088`. Twelve DOL comparisons exercise HID2 values with the paired-
single path both enabled and disabled and compare MSR/FPSCR, GQR writes, FPRs,
reader reads, and register state. The emulator does not retain HID2 SPR `0x398`
or execute Gekko `psq_l`, so the verifier supplies HID2 from the saved context
and models those loads as 8-byte reads. Their intermediate FPR contents are
overwritten by the following 32 `lfd` instructions. The global synchronization
and callback tail has its own path-only comparison through return at
`0x8007E0CC`.

The global synchronization/callback tail from `0x8007E08C` through the return
at `0x8007E0CC` now has a separate four-case path comparison. It compares the
global pointer equality gate, callback order and arguments, return state, and
the temporary set/restore of bit 0 at object offset `0x1A2`. Calls into
`func_8007EC8C` and `func_8007EB64` are intercepted at their entry points, so
their internal effects are not part of this evidence. This remains path-only;
the two callees and complete routine are still open.

`func_8007EC8C` has a full-length candidate from `0x8007EC8C` through its
return at `0x8007EDB4`. Twelve DOL cases compare the flag update, all 32 scalar
FPR saves, FPSCR, and HID2-gated paired-single stores. Unicorn does not retain
HID2 or implement `psq_st`; the verifier supplies HID2 and models each W=0
float store from the paired FPR value. This is complete path evidence with
zero routine/byte credit pending a target-accurate emulator and source-level
reconstruction.

`func_8007EB64` now has a complete candidate through `0x8007EC88`. Sixteen
DOL cases cover the bit-0 object flag gate, FPSCR restore, HID2 paired-load
path, scalar FPR0–FPR31 restores, context read order, and final machine state.
Unicorn does not retain HID2 or execute `psq_l`; the verifier supplies HID2
and models each paired load as its 8-byte context read. Those intermediate
paired FPR values are replaced by the later scalar loads. This remains
path-only evidence with zero function/byte credit.

## Next implementation work

1. Recover the real command-read callback implementation and `+0x700` header
   producer/consumer contract around `0x8007D560`.
2. Recover `func_8007DF10` and the opcode-5 saved-register/RFI tail, then
   handlers 15–19 with DSP/cache effects and the opcode-6 caller/consumer.
3. Build DOL comparisons for each callback, handler, and hardware/cache path;
   keep partial path evidence separate from routine coverage.
