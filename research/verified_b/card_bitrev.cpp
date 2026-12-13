// Dolphin CARD CARDUnlock.c: bitrev (0x800A265C).
#include <stdint.h>
extern "C" {

uint32_t bitrev(uint32_t data) {
    uint32_t wk;
    uint32_t i;
    uint32_t k = 0;
    uint32_t j = 1;

    wk = 0;
    for (i = 0; i < 32; i++) {
        if (i > 15) {
            if (i == 31) {
                wk |= ((data & (1u << 31)) >> 31) & 1;
            } else {
                wk |= (data & (1u << i)) >> j;
                j += 2;
            }
        } else {
            wk |= (data & (1u << i)) << (31 - i - k);
            k++;
        }
    }
    return wk;
}
}
