# Example native ports supplied by the user

Reviewed on 2026-10-08 at the commits below. These are architectural references
for Tom and Jerry, not dependencies currently linked into the native executable.
No source from these projects has been copied into the port. Public tree metadata
is cached under ignored `tools/local/port-references` for repeatable investigation.
The observations below come from source inspection; these four projects have
not been built or tested on this computer.

| Project | Reviewed commit | Relevant starting points |
| --- | --- | --- |
| [foxhollow](https://github.com/JackPriceBurns/foxhollow/tree/d0b6e30e4cc79b385481334f2a0a4ac3903d30f8) | `d0b6e30e4cc79b385481334f2a0a4ac3903d30f8` | Native startup, Aurora integration, synchronization shims |
| [ACGC-PC-Port](https://github.com/flyngmt/ACGC-PC-Port/tree/4099d246c927e75b4fd342ca13f4ac4395c55af5) | `4099d246c927e75b4fd342ca13f4ac4395c55af5` | 32-bit ABI, resource endianness, separate PC adapters |
| [dusklight](https://github.com/TwilitRealm/dusklight/tree/2c4960dcdfaedf9b0c96e2410a1cca2bc1657131) | `2c4960dcdfaedf9b0c96e2410a1cca2bc1657131` | Shared platform libraries and explicit game ABI configuration |
| [sms-pc-port](https://github.com/TekRantGaming/sms-pc-port/tree/ab6bf512bf666d89354162b73c17e1e7c45d7988) | `ab6bf512bf666d89354162b73c17e1e7c45d7988` | Separate GX backend, rendering tests, float fidelity |

## What carries over

Foxhollow initializes Aurora before opening the supplied disc, validates game
ID/revision, and enters native game code. Its GX shim keeps draw-sync callbacks
and pending tokens, rather than treating every platform API as an empty stub.
For WotW, startup must similarly distinguish harmless cache operations from
timing or callback behavior that affects the game. See its
[entry point](https://github.com/JackPriceBurns/foxhollow/blob/d0b6e30e4cc79b385481334f2a0a4ac3903d30f8/src/main.c)
and [GX shim](https://github.com/JackPriceBurns/foxhollow/blob/d0b6e30e4cc79b385481334f2a0a4ac3903d30f8/port/src/gx_shim.c).

ACGC separates original game code from PC file, graphics, input and audio
adapters. Its build requires 32-bit pointers, and its documentation explains
why mixed byte/u16/u32 resources need field-specific swapping. This supports
our existing x86 target and explicit big-endian GMF readers. Its documentation
and build disagree about optimization flags, so its flags should not be copied
without checking the actual code and behavior. See
[PC build](https://github.com/flyngmt/ACGC-PC-Port/blob/4099d246c927e75b4fd342ca13f4ac4395c55af5/pc/CMakeLists.txt)
and [platform documentation](https://github.com/flyngmt/ACGC-PC-Port/blob/4099d246c927e75b4fd342ca13f4ac4395c55af5/pc/DOCUMENTATION.md).

Dusklight separates native support code from game sources and links Aurora
platform facilities. Its explicit ABI configuration shares header paths and
compile definitions between the game and mod SDK. WotW should keep portable
game data and layout definitions separate from the window/renderer adapter;
changing a target's pointer size needs a layout audit. See
[build targets](https://github.com/TwilitRealm/dusklight/blob/2c4960dcdfaedf9b0c96e2410a1cca2bc1657131/CMakeLists.txt)
and [ABI configuration](https://github.com/TwilitRealm/dusklight/blob/2c4960dcdfaedf9b0c96e2410a1cca2bc1657131/cmake/GameABIConfig.cmake).

SMS provides a separate GX/GD-to-OpenGL backend with SDL2 window and EGL test
paths. Its build has independent renderer tests and disables automatic float
contraction; the top-level build also preserves explicit fused operations.
The renderer README records gaps, so self-tests alone must not be treated as
proof of complete game rendering. This is a useful example for testing quads,
texture sampling, blending and display lists before joining a full frame. See
[GX build](https://github.com/TekRantGaming/sms-pc-port/blob/ab6bf512bf666d89354162b73c17e1e7c45d7988/platform/gx/CMakeLists.txt),
[GX implementation notes](https://github.com/TekRantGaming/sms-pc-port/blob/ab6bf512bf666d89354162b73c17e1e7c45d7988/platform/gx/README.md)
and [main build](https://github.com/TekRantGaming/sms-pc-port/blob/ab6bf512bf666d89354162b73c17e1e7c45d7988/CMakeLists.txt).

## Application to this checkout

The current font layer already emits portable glyph quads, with platform drawing
behind a separate Win32 adapter. The PC build preserves four-byte pointers,
parses asset integers explicitly, and verifies native output against the original
CPU code. Those choices fit the approaches above.

The next rendering investigation should inventory WotW's PSR graphics calls,
their GX state and any FIFO writes before selecting a backend. Aurora is a
candidate for a broad SDK replacement. A smaller SDL/OpenGL backend is another
candidate, particularly if the renderer only needs a subset initially. Neither
has been integrated or verified for WotW, and a choice should account for the
current 32-bit target, header/object layouts and actual PSR requirements.

WotW uses its own Dundee/PSR engine and GMF/GDS formats. These projects' game
logic and resource formats cannot supply the missing Tom and Jerry frontend,
geometry, animation, collision or combat code. Continue recovering those paths
from the verified local DOL, with the original formatted text wrapper and
title geometry as the immediate next targets. Input, timing, audio and saves
need real adapters as their original call paths become understood.
