# Renderer, 3D math and core-engine recovery

Active scope: original GTJE5L revision 0 code in `engine_candidates.cpp`.
The Windows port is outside this task. The whole renderer/engine is unfinished.

Latest completed milestone: 275 functions, 35,672 original code bytes, and 58,939
original/candidate comparisons. All checked return values, preserved ABI
registers, final MSR, non-stack RAM write footprints/final bytes and ordered MMIO accesses
matched in those fixtures. This is behavioral evidence, not instruction matching
or a complete-game rebuild. The original renderer is never replaced with stubs
in the engine verifier.

| Batch | Functions | Original bytes | Compared calls | Main work |
| --- | ---: | ---: | ---: | --- |
| 01 | 16 | 1,264 | 1,817 | Interface transforms, texture dimensions, light state, joints, resource trees, interrupt MMIO |
| 02 | 16 | 2,800 | 3,731 | Quaternion conversion, vector/matrix transforms, determinants, font advances, projection |
| 03 | 16 | 4,052 | 3,686 | Frame initialization, shader overrides, matrix inverse/composition, resource lifetime, directional lights |
| 04 | 16 | 1,972 | 1,876 | Character lights, channel colours, copy clear/filter/clamp/gamma, display-copy FIFO |
| 05 | 16 | 2,368 | 7,337 | Tree insertion/rebalancing, channel control, texture tiles/mips/palettes/cache regions, indirect rendering |
| 06 | 16 | 1,684 | 4,320 | TEV colour/alpha combiners, konst colours, swaps, alpha/depth tests, stage routing and texture callbacks |
| 07 | 16 | 3,504 | 5,910 | Texture/CI descriptors, original callback-driven texture and palette loads, coordinate state, texture memory layout, copy dimensions, shader lookup |
| 08 | 16 | 1,172 | 3,072 | Blend/depth/pixel formats, scissor and clip bounds, culling, coplanar state, field mode/masks |
| 09 | 16 | 4,836 | 5,848 | Vertex descriptors/formats, array bindings, matrix indices, viewport and descriptor getters |
| 10 | 16 | 1,428 | 3,909 | Texture-coordinate generation, FIFO/interrupt control, draw tokens, primitive flush and line/point state |
| 11 | 16 | 632 | 3,356 | Pixel-engine halfword access, GX dirty-state dispatch, PSR shadow/settings and TEV setup |
| 12 | 16 | 648 | 3,442 | Primitive submission, render-buffer reset, sizing helpers and PSR state interfaces |
| 13 | 16 | 2,148 | 2,287 | Projection, matrix/light uploads, PSR material lighting, texture copies and fog range (restricted paired-memory model) |
| 14 | 16 | 1,732 | 2,339 | Spotlight falloff, texture LOD, fog, copy scaling, native interrupt/arena/console helpers and DSP mailbox MMIO |
| 15 | 32 | 3,048 | 2,928 | Vertical scale-factor search, OS exception/interrupt/context/scheduler state and SI commands |
| 16 | 16 | 2,164 | 2,422 | PSR render-pass setup, projection math, quad queue, joint clearing, resource/frame and core timing state |
| 17 | 1 | 112 | 16 | DSP task queue insertion and task-state initialization |
| 18 | 1 | 20 | 54 | DSP sample-rate status bit |
| 19 | 1 | 88 | 56 | Render-list allocation and cursor update |

Counts are grouped by function's original recovery batch; later integration tests
also recheck earlier primitives. In particular, batch 07 adds 384 checks of texture
cache-region and palette-object initialization recovered in batch 05.

Run `python tools/verify_player.py --engine-only` to compile and verify the engine.
The default `tools/verify_player.py` also rebuilds/tests the standalone gameplay
module and invokes the independent frontend suite. A failed suite does not stop
the other suites from running and still makes the combined command fail.

Latest shared-suite run: engine passed (275 functions / 58,939 calls) and
frontend/audio passed (164 functions / 15,107 calls). Gameplay/environment could
not compile environment_candidates.cpp: undeclared symbols, missing f64 and
incompatible function-call signatures. The default full-source build also fails
at that independent module. Its failing manifest remains visible; this is not a
combined-build pass. The isolated engine build described below succeeds.

`build/research/engine-verification.json` binds evidence to SHA-256 hashes of the
original DOL, source, types, linker script, registry, verifier and emitted PPC
object/ELF. `engine_evidence.py` rejects stale evidence. Negative checks confirmed
that changed source, an altered object and an extra unhashed registry are rejected.

`tools/build_original.py` builds a partial recovered-source relocatable bundle.
Its `WOTW_ENGINE_MODULE` define gives the engine ownership of shared lighting, settings and render-state symbols
also retained in the legacy standalone gameplay module. Those are not counted
twice. All 275 engine entry points are present exactly once in the isolated
engine bundle and in the seven-module link probe (environment excluded).
An analogous `WOTW_FRONTEND_MODULE` guard preserves standalone HUD
implementations while giving their combined-build definitions to the independent
frontend module. No duplicate-symbol suppression or weak-symbol workaround is used.

Texture loading executes the original DOL's default texture/palette callbacks at
`0x800A8F64` and `0x800A9060`, and observes their input arguments/order. They are
not host replacements. The original `memset` at `0x80082874` also executes in the
original texture initializer. Descriptor command-byte changes retain full 32-bit
writes to preserve the original access footprints. Callback and GPU command
traces match along with defined CPU results and RAM state in the tested fixtures.

The unlabeled helper at `0x800A70C8` is now explicitly named in `asm/gx/GXLight.s`.
It is separate from the preceding `GXSetChanCtrl`: 184 bytes plus 100 bytes,
preserving the original 284-byte range without double counting. Texture-cache
even-size tests use the original defined enum domain 0..2; invalid even-size
values depend on an uninitialized original scratch register.

Next: remaining PSR render paths, light construction and graphics math in
16-function batches. Cache-flush paths containing `sc`, paired-single arithmetic,
and privileged SPR writes need explicit emulation support before claiming proof.
Hardware timing, cache coherence, FPSCR exception flags, scratch registers and
private compiler stack spills are outside current engine verification coverage.

Batch 10 also verifies CP/PE halfword MMIO, texture generation across all source
enums and matrix slots, unsupported token branches, low-byte versus bit flags,
and flush packet lengths at four-byte and 32-byte boundaries. Batch 09 splits
previously unlabeled descriptor getters at 0x800A488C and 0x800A4FF0 in
asm/gx/GXAttr.s without altering instruction bytes.

Batch 11 compares pixel-engine read/modify/write access widths/order and all GX
dirty-mask combinations. Texture-map fixtures use valid slots 0..7 or disabled
sentinels. Shadow intensity tests cover every value 0..259 and unsigned extremes;
renderer-limit tests retain signed index comparison, zero maximum no-op behavior
and adjacent negative indices. The display-size getters return the original
640 by 448 constants. Light/projection uploads were deferred at that milestone;
batch 13 now covers their restricted paired-memory domain described below.

Batch 12 verifies GXBegin with all 32 low dirty masks plus high-bit masks,
optional flush, repeated draw submission and exact FIFO access widths/order.
Its dependencies execute real original DOL code on the reference side and
recovered source on the candidate side. Render-buffer reset checks wrapping
pointer arithmetic and all 512 reset bytes. Getter output tests include aliasing
with each other and with their global input words. Integer logarithm fixtures
are nonnegative: the original arithmetic-right-shift loop does not terminate
for negative inputs. GXFlush remains deferred because its original barrier at
0x800883F8 executes sc; it is not substituted with sync or counted as verified.

Batch 13 adds a restricted instruction-level adapter in engine_paired_memory.py.
The reference retains its original DOL bytes. The adapter decodes only psq_l and
psq_st with W=0 and QR0 in explicitly audited GX ranges; it models eight-byte
loads/stores and preserves both lanes. It does not replace whole renderer
functions with implementations derived from their C++ candidates. Stores feed the
same write-footprint and ordered MMIO hooks as native instructions. Scalar
modification of a loaded first lane, missing paired loads, nonzero quantization
indices and unsupported values are rejected. Unknown instructions elsewhere
still fail in Unicorn. Five synthetic instruction probes plus seven decoder
cases run before verification. Instruction semantics were checked against the
[Dolphin paired load/store interpreter](https://github.com/dolphin-emu/dolphin/blob/master/Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStorePaired.cpp).

Of the 275 entries, 265 use native Unicorn execution throughout the reference;
10 execute this paired-memory model (18,942 modeled instructions across fixtures).
Those ten are the six GX projection/matrix/light functions, func_800B5D64,
func_800B8AEC, func_800B5F40 and the render-pass initializer func_800B4BB0. Evidence is model-backed, not a hardware oracle.
Their verified domain is finite normal float32 values and signed zero, with QR0
unquantized paired transfers. Denormals, NaNs/infinities, paired arithmetic,
other GQR modes and exceptional FPSCR behavior are excluded. The adapter is
SHA-256-bound in the report and required by inventory ingestion; per-function
inventory evidence carries the instruction model when used.

Lighting tests cover material flag/alpha branches and 0..63 uploaded lights,
including shift boundaries at 31/32/63. Projection tests include overlapping
source/cache layouts. CopyTex tests span pixel formats, depth-copy flags and
clear-byte boundaries. Fog-range tests preserve low-byte enable branching
separately from the packed enable bit. GXClearBoundingBox is 56 bytes; the
following original helper at 0x800A6BCC is now explicitly labeled in GXFrameBuf.s
so its 400 bytes are not wrongly attributed to the recovered bounding-box code.

Batch 14 recovers the original 400-byte spotlight falloff helper at 0x800A6BCC,
including all six falloff modes and invalid-angle/mode fallback paths. Its cosf
call executes the original SDK dependency at 0x800813EC on both sides. LOD tests
cover min/mag filters, fractional LOD, bias clamps, edge behavior, anisotropy and
packed descriptor preservation. Fog tests cover perspective/orthographic modes,
degenerate ranges, normalized exponent packets, colours and finite random ranges.
Fog and display-copy scaling execute the original unsigned conversion helper at
0x8007FF04. Display-copy tests cover quantization, odd-denominator correction and
1024-line clamping; zero quantized divisors are excluded because C++ division by
zero has no defined behavior. LOD lookup fixtures use the defined enum 0..5.

OSDisableInterrupts/OSEnableInterrupts/OSRestoreInterrupts execute native mfmsr
and mtmsr instructions, with EE, ME and RI combinations and FP enabled. No service
stubs or new instruction models are used for these. Final MSR is now compared
for all 58,939 engine calls as well as defined returns, preserved ABI registers,
non-stack RAM state and ordered MMIO. DSP tests cover status bits, high/low read
order and 16-bit writes. Arena and console helpers include stateful setter/getter
sequences and null/zero console-info fallback. Hardware interrupts, mailbox
consumption side effects and timing are not modeled.

Batch 15 recovers GXGetYScaleFactor as the original two-direction search, retaining
float32 rounding, 16-bit source/target truncation, odd-denominator adjustment,
line clamping and the previous-scale return when crossing the target. Its 360
comparisons cover deterministic and random reachable dimensions. The original
conversion helper still executes on both sides. Verified search inputs have
positive source/target heights, reachable targets no larger than 1024 and nonzero
quantized divisors throughout; nonterminating/zero-divisor inputs are excluded.

OS handler tests distinguish exception low-byte indices from signed-16 interrupt
indices, and check previous-handler returns followed by getters. Context clearing
covers matching/nonmatching active FPU context pointers. Scheduler disabling
retains actual interrupt instructions, restores MSR, and tests wrapping nested
counts. SI tests cover pending-versus-active channel cases and exact volatile
register addresses, access widths and command-transfer ordering. These routines
use native Unicorn instructions without paired-memory models or service stubs.

Batch 16 recovers a full render-pass
initializer using the verified GX primitives, preserving fog/blend/channel
setup, vertex descriptors, matrix uploads and projection state. C_MTXOrtho keeps
its existing catalog symbol name, but its formulas follow the original code,
including perspective coefficients and a -1 matrix element. The quad queue
preserves colour-pointer aliasing, optional clipping state, resource gating and
the fourth resource-derived colour word at 0x801887F4. Queue tests retain free
capacity; the original diagnostic call on overflow remains a dependency outside
the tested domain. Draw-token tests cover normal and wrapped 16-bit GPU fences.
Joint clearing follows the original arithmetic shift rules at group boundaries;
frame lookup covers null tables. Texture sizing, unsigned comparator and core
timer setter/getter sequences also pass.

The comparator at 0x800B28C8 now has an explicit global label. The preceding
wrapper func_800B2870 is 88 bytes, and the comparator 44, preserving the original
132-byte range without changing instruction bytes or double-counting them.

Engine verification now links with research/engine.ld, a dedicated snapshot of
the shared symbol map; its content is hashed in the report and checked by
engine_evidence.py. Shared player.ld edits cannot silently invalidate or change
this independent engine proof. The initial snapshot retains original dependency
addresses and recovered-symbol ownership. Future engine dependencies belong in
engine.ld as well as the shared map if required by standalone gameplay linking.

Run tools/build_original.py --engine-only for the isolated engine relocatable
build at build/original-engine-build/original_recovered_engine.o. The default
command still builds every module and currently fails on the independent
environment source. A seven-module relocatable link probe excluding that broken
module also succeeds; all 275 engine symbols are defined exactly once in both
artifacts. Neither artifact is an executable or whole-game rebuild.

Batches 17–19 added DSPAddTask (112 bytes), AIGetDSPSampleRate (20 bytes),
and func_800B1AA8 (88 bytes). The task-queue tests cover stable-priority append
cases and interrupt-state variants; DSP status tests exercise 54 control-word
patterns and compare ordered MMIO; allocator tests cover successful reservations
and cursor movement. The allocator overflow diagnostic dependency is excluded
from the current fixture. All three additions passed the hash-bound engine suite.
