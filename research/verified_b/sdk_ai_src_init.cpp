// Dolphin SDK ai.c __AI_SRC_INIT (0x8009B170): synchronises the stream sample-rate converter. It repeatedly plays
// one sample at 32 kHz and one at 48 kHz (waiting on the sample counter 0xCC006C08 each time), measures the 48 kHz
// sample's duration with OSGetTime and stops; when the duration falls in one of the two calibrated windows (computed
// by AIInit into 0x80259C20.. as 64-bit tick values) it picks that window's settle delay, then spins until the delay
// has passed. Register accesses are kept in the original order (the test compares them through an AI device model).
#include <stdint.h>

#define AICR (*(volatile uint32_t *)0xCC006C00u)
#define AISCNT (*(volatile uint32_t *)0xCC006C08u)
#define T64(hi_off) ((int64_t)(((uint64_t)(*(volatile uint32_t *)(0x802613A0u - (hi_off))) << 32) | \
                               *(volatile uint32_t *)(0x802613A0u - (hi_off) + 4)))

extern "C" {
int64_t func_8008E848(void);   // OSGetTime

void func_8009B170(void) {
    int64_t t2 = 0, adj = 0;
    int done = 0;
    while (!done) {
        AICR = (AICR & ~0x20u) | 0x20;
        AICR = AICR & ~2u;
        AICR = (AICR & ~1u) | 1;
        uint32_t s = AISCNT;
        while (s == AISCNT)
            ;
        int64_t t1 = func_8008E848();
        AICR = (AICR & ~2u) | 2;
        AICR = (AICR & ~1u) | 1;
        s = AISCNT;
        while (s == AISCNT)
            ;
        t2 = func_8008E848();
        int64_t diff = t2 - t1;
        int64_t bound1 = T64(0x7780), bound2 = T64(0x7778), buffer = T64(0x7760);
        AICR = AICR & ~2u;
        AICR = AICR & ~1u;
        if (diff < bound1 - buffer) {
            adj = T64(0x7770);
            done = 1;
        } else if (!(diff < bound1 + buffer) && diff < bound2 - buffer) {
            adj = T64(0x7768);
            done = 1;
        } else {
            done = 0;
        }
    }
    int64_t target = t2 + adj;
    while (func_8008E848() < target)
        ;
}
}
