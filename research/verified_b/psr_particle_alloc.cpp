// PSR particle range allocator (0x800BA6BC). Finds n consecutive free particle slots in the free list (effect state
// 0x801F7D64: list +0x14 of {flags (bit 0 used), free run length} halfword pairs, search hint +0x24 or -1, emitter
// count +0x20; configuration 0x80188884: +0x24 emitter limit, +0x28 particle count). Starting at the hint it walks
// free runs, skipping used slots, until one is long enough; it returns -1 when none is (reporting error 9 through
// 0x800B9E08 when the emitter table is also full). Allocating at the hint moves the hint past the range (to the
// next free slot, or -1), and the remainder of the run keeps its shortened length.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SFX 0x801F7D64u
#define CFG 0x80188884u
#define LIST W(SFX + 0x14)
#define HINT W(SFX + 0x24)
#define ACTIVE W(SFX + 0x20)
#define EMITTER_LIMIT W(CFG + 0x24)
#define PARTICLES W(CFG + 0x28)

extern "C" void func_800B9E08(int error);

extern "C" uint32_t func_800BA6BC(uint32_t n) {
    uint32_t p = HINT;
    int found = 0;
    if (p == 0xFFFFFFFF || ACTIVE >= EMITTER_LIMIT) {
        if (ACTIVE >= EMITTER_LIMIT)
            func_800B9E08(9);
        return 0xFFFFFFFF;
    }
    uint32_t list = LIST;
    do {
        uint32_t run = H(list + p * 4 + 2);
        if (run >= n) {
            found = 1;
            continue;
        }
        p += run;
        if (p >= PARTICLES) {
            found = 1;
            continue;
        }
        if (H(list + p * 4) & 1) {
            do {
                p++;
                if (p >= PARTICLES) {
                    found = 1;
                    break;
                }
            } while (H(LIST + p * 4) & 1);
            if (found)
                continue;
        }
        if (p >= PARTICLES)
            found = 1;
    } while (!found);
    uint32_t lim = PARTICLES;
    if (p >= lim)
        return 0xFFFFFFFF;
    if (HINT == p) {
        uint32_t l = LIST;
        if (n < H(l + p * 4 + 2)) {
            HINT = p + n;
        } else {
            uint32_t q = p + n;
            int none = 0;
            if (q >= lim) {
                none = 1;
            } else if (H(l + q * 4) & 1) {
                do {
                    q++;
                    if (q >= lim) {
                        none = 1;
                        break;
                    }
                } while (H(LIST + q * 4) & 1);
            }
            if (!none && q >= PARTICLES)
                none = 1;
            HINT = none ? 0xFFFFFFFF : q;
        }
    }
    uint32_t l = LIST;
    uint16_t run = H(l + p * 4 + 2);
    if (n < run)
        H(l + (p + n) * 4 + 2) = run - n;
    return p;
}
