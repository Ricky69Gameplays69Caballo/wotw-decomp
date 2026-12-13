// UNVERIFIED draft. func_800CB98C (0x800CB98C, ~0x3F4 B): per-frame volume/pitch ramp update. Nine accumulated 32-bit targets (r13-0x7550 .. r13-0x7530, step 4)
// are consumed 1/160th at a time (clamped to +-20 steps) and written as a 9 x 6 byte table at 0x80231D40 (u32 old value, s16 negated step), then flushed.
// func_800CBD84 (zero all nine accumulators) follows the blr (0x800CBD84..0x800CBDAC).
#include "H_common.h"
extern "C" {

#define ACC(i) U32(0x802613A0u - 0x7550u + 4u * (i))

void func_800CB98C(void) {
    uint8_t *const out = reinterpret_cast<uint8_t *>(0x80231D40u);
    for (uint32_t i = 0; i < 9; ++i) {
        int32_t v = static_cast<int32_t>(ACC(i));
        int32_t step = v / 160;                                  // mulhw 0x66666667 >> 6, sign-corrected
        uint8_t *rec = out + i * 6;                              // unaligned u32 followed by s16
        if (step != 0) {
            if (step > 20) step = 20;
            if (step < -20) step = -20;
            *reinterpret_cast<uint32_t *>(rec) = static_cast<uint32_t>(v);
            ACC(i) = static_cast<uint32_t>(v - step * 160);
            *reinterpret_cast<int16_t *>(rec + 4) = static_cast<int16_t>(-step);
        } else {
            ACC(i) = 0;
            *reinterpret_cast<uint32_t *>(rec) = 0;
            *reinterpret_cast<int16_t *>(rec + 4) = 0;
        }
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(0x80231D40u, 0x36);   // DCFlushRange
}

void func_800CBD84(void) { for (uint32_t i = 0; i < 9; ++i) ACC(i) = 0; }
}
