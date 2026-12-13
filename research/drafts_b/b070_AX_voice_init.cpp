// UNVERIFIED draft. func_800CC860 (0x800CC860, ~0x200 B): initialises the 64 voice records and the DSP parameter blocks of the mixer.
// Memory: block table 0x80231D80 (64 x 0xF4 = 0x3D00), 64 x 0x40 secondary blocks at +0x3D00 (0x1000), 64 x 0x100 sample-info blocks at +0x4D00 (0x4000),
// voice records at 0x80231D80 + 0x10000 - 0x7300 (64 x 0x22C).
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

void func_800CC860(void) {
    const uint32_t blocks = 0x80231D80u;
    const uint32_t bus_clock = U32(0x800000F8u);                                          // OS bus speed
    SD(-0x7528) = static_cast<uint32_t>((static_cast<uint64_t>(0x51EB851Fu) * bus_clock) >> 32) >> 7;   // bus_clock / 40000 * ... DSP cycle budget per frame (= bus/4/... scaled)
    SD(-0x7524) = 0;
    for (uint32_t i = 0; i < 0x1E8 * 8; ++i) U32(blocks + i * 4) = 0;                     // clear 0x3D00 bytes
    for (uint32_t i = 0; i < 0x80 * 8; ++i)  U32(blocks + 0x3D00 + i * 4) = 0;            // clear 0x1000 bytes
    uint8_t *const voices = reinterpret_cast<uint8_t *>(blocks + 0x10000 - 0x7300);
    for (uint32_t i = 0; i < 0x458 * 8; ++i) U32(reinterpret_cast<uint32_t>(voices) + i * 4) = 0;   // clear 64 x 0x22C bytes
    for (uint32_t i = 0; i < 0x40; ++i) {
        uint8_t *v = voices + i * 0x22C;
        const uint32_t pb  = blocks + i * 0xF4;
        const uint32_t pb2 = blocks + 0x3D00 + i * 0x40;
        const uint32_t pb3 = blocks + 0x4D00 + i * 0x100;
        U32(reinterpret_cast<uint32_t>(v) + 0x18) = i;
        U32(reinterpret_cast<uint32_t>(v) + 0x30) = reinterpret_cast<uint32_t>(v) + 0x34;
        U32(reinterpret_cast<uint32_t>(v) + 0x134) = pb2;
        U16(reinterpret_cast<uint32_t>(v) + 0x146) = 0;
        U16(reinterpret_cast<uint32_t>(v) + 0x16E) = 0;
        U32(reinterpret_cast<uint32_t>(v) + 0x1C) = 0xA4;                                 // everything dirty on first publish
        U32(reinterpret_cast<uint32_t>(v) + 0x28) = 0;
        U32(reinterpret_cast<uint32_t>(v) + 0x24) = 0;
        U16(reinterpret_cast<uint32_t>(v) + 0x184) = 0; U16(reinterpret_cast<uint32_t>(v) + 0x182) = 0; U16(reinterpret_cast<uint32_t>(v) + 0x180) = 0;
        U16(reinterpret_cast<uint32_t>(v) + 0x17E) = 0; U16(reinterpret_cast<uint32_t>(v) + 0x17C) = 0; U16(reinterpret_cast<uint32_t>(v) + 0x1F2) = 0;
        if (i == 0x3F) {                                                                  // last block terminates the chain
            U16(pb + 2) = 0; U16(pb + 0) = 0; U16(reinterpret_cast<uint32_t>(v) + 0x13A) = 0; U16(reinterpret_cast<uint32_t>(v) + 0x138) = 0;
        } else {                                                                          // link to the next block (hi/lo halves)
            const uint32_t next = pb + 0xF4;
            U16(reinterpret_cast<uint32_t>(v) + 0x138) = static_cast<uint16_t>(next >> 16);
            U16(reinterpret_cast<uint32_t>(v) + 0x13A) = static_cast<uint16_t>(next);
            U16(pb + 0) = static_cast<uint16_t>(next >> 16); U16(pb + 2) = static_cast<uint16_t>(next);
        }
        U16(reinterpret_cast<uint32_t>(v) + 0x13C) = static_cast<uint16_t>(pb >> 16);     // self address in the shadow
        U16(reinterpret_cast<uint32_t>(v) + 0x13E) = static_cast<uint16_t>(pb);
        U16(pb + 4) = static_cast<uint16_t>(pb >> 16); U16(pb + 6) = static_cast<uint16_t>(pb);
        U16(reinterpret_cast<uint32_t>(v) + 0x170) = static_cast<uint16_t>(pb2 >> 16); U16(reinterpret_cast<uint32_t>(v) + 0x172) = static_cast<uint16_t>(pb2);
        U16(pb + 0x38) = static_cast<uint16_t>(pb2 >> 16); U16(pb + 0x3A) = static_cast<uint16_t>(pb2);
        U16(reinterpret_cast<uint32_t>(v) + 0x186) = static_cast<uint16_t>(pb3 >> 16); U16(reinterpret_cast<uint32_t>(v) + 0x188) = static_cast<uint16_t>(pb3);
        U16(pb + 0x4E) = static_cast<uint16_t>(pb3 >> 16); U16(pb + 0x50) = static_cast<uint16_t>(pb3);
        U32(reinterpret_cast<uint32_t>(v) + 0x0C) = 1;
        reinterpret_cast<void (*)(void *)>(0x800CA2B4u)(v);                               // put the record in the free list
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(blocks, 0x3D00);          // DCFlushRange
}

uint32_t func_800CC814(void) { return 0x80231D80u; }                                     // address of the DSP block table
}
