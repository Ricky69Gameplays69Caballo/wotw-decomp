// UNVERIFIED draft. func_800CB544 (0x800CB544, 928 B): audio mixer initialisation (AXInitMixer): clears the output / command-list buffers, builds the
// first command list and starts the audio interface DMA.
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

// Argument: r3 = mixer mode stored at r13-0x7558 (1 = triple-buffered command lists, else double-buffered)
void func_800CB544(uint32_t mode) {
    const uint32_t base = 0x80230000u - 0x2D60u;                         // buffer arena (0x780 byte output set followed by command lists)
    SD(-0x7588) = 0;                                                     // current command-list index
    SD(-0x7584) = 0;                                                     // secondary index
    SD(-0x7558) = mode;
    SD(-0x7564) = 0;
    for (uint32_t i = 0; i < 6 * 0x140; i += 4) U32(base + i) = 0;       // clear the first 0x780 bytes (six 0x140 byte blocks, open-coded as 80 stores each)
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(base, 0x780);              // DCFlushRange
    for (uint32_t i = 0; i < 2 * 0x140; i += 4) U32(base + 0x780 + i) = 0;                 // clear the first command-list buffer (0x280 bytes)
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(base + 0x780, 0x280);
    reinterpret_cast<void (*)(void)>(0x800CB478u)();                                       // reset the voice table
    reinterpret_cast<void (*)(uint32_t)>(0x8009AA4Cu)(0x80090000u - 0x4CD4u);              // AIRegisterDMACallback(AX frame callback = func_800CB174 wrapper)
    // build the very first command list so that the DSP has something to run when the AI interrupt starts the stream
    if (mode == 1) reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CAA88u)(base + 0x780, base + 0x500);
    else           reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x800CAA88u)(base + 0x780, base + 0x280);
    SD(-0x7580) = 1;                                                                       // "mixer running" flag
    SD(-0x7570) = 0;                                                                       // no per-frame user hook yet
    if (mode == 1) {                                                                       // triple-buffered: hand list #SD(-0x7584) to the AI and advance (mod 2)
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8009AA90u)(base + SD(-0x7584) * 0x280, 0x280);   // AIInitDMA(list, 0x280)
        SD(-0x7584) = (SD(-0x7584) + 1) & 1;
    } else {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x8009AA90u)(base + SD(-0x7588) * 0x280, 0x280);
    }
    reinterpret_cast<void (*)(void)>(0x8009AB18u)();                                       // AIStartDMA
}
}
