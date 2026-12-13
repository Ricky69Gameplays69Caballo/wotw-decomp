// PSR effect removal (0x800BB0A0). Removes effect i (effect state 0x801F7D64: records +0x10 of 0xE8 bytes, count
// +0x28): if it holds a block of one of the fixed-size pools (+0x38, 32 bytes each: block size +0xC, free count
// +0x14, used flags +0x18, base +0x1C; the effect's pool index +0xDC or -1) the block is returned, then the last
// effect's record, and its per-effect data (bank +8, size +0xC), move into the freed slot.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SFX 0x801F7D64u

extern "C" void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy

extern "C" void func_800BB0A0(uint32_t i) {
    if (i >= W(SFX + 0x28))
        return;
    uint32_t e = W(SFX + 0x10) + i * 0xE8;
    uint32_t block = W(e);
    if (block == 0)
        return;
    int pool = (int)W(e + 0xDC);
    if (pool != -1) {
        uint32_t pl = W(SFX + 0x38) + pool * 32;
        uint32_t idx = (block - W(pl + 0x1C)) / W(pl + 0xC);
        B(W(pl + 0x18) + idx) = 0;
        W(pl + 0x14) = W(pl + 0x14) + 1;
    }
    W(e) = 0;
    uint32_t n = W(SFX + 0x28) - 1;
    W(SFX + 0x28) = n;
    uint32_t last = W(SFX + 0x10) + n * 0xE8;
    for (int k = 0; k < 0xE8; k += 4)
        W(e + k) = W(last + k);
    uint32_t bank = W(SFX + 8);
    if (bank != 0) {
        uint32_t size = H(SFX + 0xC);
        func_800827D0((void *)(bank + i * size), (void *)(bank + W(SFX + 0x28) * size), size);
    }
}
