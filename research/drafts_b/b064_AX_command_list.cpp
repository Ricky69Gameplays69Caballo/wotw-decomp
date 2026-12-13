// UNVERIFIED draft (OUTLINE of the command emission order). func_800CAA88 (0x800CAA88, 1712 B): builds the per-frame DSP command list for the mixer.
// The list is a stream of 16-bit words written at the cursor r13-0x759C; a "budget" accumulator at r13-0x7598 tracks the DSP cycle cost of the commands
// emitted (start value 0x1A9).  Every command is: opcode (u16), then its operands as big-endian halfword pairs (hi, lo of 32-bit addresses).
#include "H_common.h"
extern "C" {

#define LIST_CURSOR U32(0x802613A0u - 0x759Cu)       // uint16_t* write pointer
#define CYCLES      U32(0x802613A0u - 0x7598u)       // accumulated cost
#define MIXER_MODE  U32(0x802613A0u - 0x7590u)       // 0 = stereo, 1 = stereo+aux, 2 = surround

static inline void push16(uint16_t v) { *reinterpret_cast<uint16_t *>(LIST_CURSOR) = v; LIST_CURSOR += 2; }
static inline void push32(uint32_t v) { push16(static_cast<uint16_t>(v >> 16)); push16(static_cast<uint16_t>(v)); }

// func_800CAA88(output_buffer = r3, aux_buffer = r4)
void func_800CAA88(uint32_t output_buffer, uint32_t aux_buffer) {
    uint32_t *const list_start = reinterpret_cast<uint32_t *>(LIST_CURSOR);
    (void)aux_buffer;
    CYCLES = 0x1A9;
    push16(0); push32(reinterpret_cast<uint32_t (*)(void)>(0x800CB980u)());          // cmd 0 : begin frame, operand = address of the voice parameter area
    CYCLES += 0x2E44;
    switch (MIXER_MODE) {
    case 0: push16(7);    push32(output_buffer); CYCLES += 0x546; break;               // cmd 7  : mix to the stereo output buffer
    case 1: push16(0x11); push32(output_buffer); CYCLES += 0x5E6; break;               // cmd 0x11: stereo + auxiliary send
    default: break;
    }
    push16(2); push32(reinterpret_cast<uint32_t (*)(void)>(0x800CC814u)());          // cmd 2 : process active voices (operand = voice list)
    push16(3);                                                                         // cmd 3 : sample-rate conversion barrier
    if (MIXER_MODE == 2) {                                                             // surround: the extra pass builds the rear channels
        uint32_t address;
        reinterpret_cast<void (*)(uint32_t *)>(0x800CA6A4u)(&address);                // returns the matrix-surround coefficient block
        if (address != 0) {
            push16(0x13); push32(address);                                             // cmd 0x13 : surround mix
            reinterpret_cast<void (*)(uint32_t *)>(0x800CA6D8u)(&address); push32(address);
            reinterpret_cast<void (*)(uint32_t *)>(0x800CA6F8u)(&address); push32(address);
            reinterpret_cast<void (*)(uint32_t *)>(0x800CA714u)(&address); push32(address);
            reinterpret_cast<void (*)(uint32_t *)>(0x800CA734u)(&address); push32(address);
            reinterpret_cast<void (*)(uint32_t *)>(0x800CA754u)(&address); push32(address);
            CYCLES += 0xDED;
        }
        push16(0x10); reinterpret_cast<void (*)(uint32_t *)>(0x800CA7C4u)(&address); push32(address);   // cmd 0x10 : final surround output
        reinterpret_cast<void (*)(uint32_t *)>(0x800CA7E0u)(&address);
        CYCLES += 0xDED;
    } else {                                                                           // stereo modes: optional "dolby-like" matrix and the aux return
        uint32_t address;
        reinterpret_cast<void (*)(uint32_t *)>(0x800CA6A4u)(&address);
        if (address != 0) { push16(4); reinterpret_cast<void (*)(uint32_t *)>(0x800CA6F8u)(&address); push32(address); CYCLES += 0xDED; }   // cmd 4 : aux A
        reinterpret_cast<void (*)(uint32_t *)>(0x800CA774u)(&address);
        if (address != 0) { push16(5); push32(address); reinterpret_cast<void (*)(uint32_t *)>(0x800CA7A8u)(&address); push32(address); CYCLES += 0xDED; }  // cmd 5 : aux B
    }
    // final: optional 0x12 (crossfade) / 0xE / 0xF (DMA to the AI buffer, 0x300 byte descriptor) and DCFlushRange(list, size) before the DSP is kicked
    if (reinterpret_cast<uint32_t (*)(void)>(0x800CA6A4u) /* feature flag */ != nullptr) {}
    push16(0xE); push16(0xF);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(reinterpret_cast<uint32_t>(list_start), 0x300);       // DCFlushRange
}
}
