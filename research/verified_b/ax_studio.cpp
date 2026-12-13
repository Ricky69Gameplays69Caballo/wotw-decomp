// Dolphin AX AXProf/AXSPB: __AXPrintStudio (0x800CB98C, func_800CB98C). Each of the nine studio volumes ramps by at most 20
// steps of 160 per frame: the DSP studio block (0x80231D40, 6-byte entries {u32 start value, s16 per-sample delta}) gets the
// current value and the negated step, the pending difference is reduced accordingly; then the block is flushed.
#include <stdint.h>
extern "C" {

void func_80089D20(void *addr, uint32_t len);   // DCFlushRange

#define STUDIO ((uint8_t *)0x80231D40u)
#define SDA(off) (*(int32_t *)(0x802613A0u - (off)))

static inline void ramp(int32_t *pending, uint8_t *e) {
    int32_t v = *pending;
    int32_t step = v / 160;
    if (step) {
        if (step > 20) step = 20;
        if (step < -20) step = -20;
        *(int32_t *)e = v;
        *pending = *pending - step * 160;
        *(int16_t *)(e + 4) = (int16_t)-step;
    } else {
        *pending = 0;
        *(int32_t *)e = 0;
        *(int16_t *)(e + 4) = 0;
    }
}

void func_800CB98C(void) {
    int i;
    for (i = 0; i < 9; i++) ramp(&SDA(0x7550 - i * 4), STUDIO + i * 6);
    func_80089D20(STUDIO, 0x36);
}
}
