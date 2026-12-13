// PSR effect instance add (0x800BAAF8). Takes the next effect record (effect state 0x801F7D64: records +0x10 of 0xE8
// bytes, count +0x28 below the configured limit 0x801888B0; type 0xFFFF is refused). A pooled effect borrows a
// block from the fixed-size pool for this model of this bank (pools +0x38, 32 bytes each, count +0x30: bank +0,
// model +4, block size +0xC, header size +0x10, free +0x14, used flags +0x18, base +0x1C), copying the model's
// template data past the header and recording the pool (+0xDC); otherwise the record points at the bank's model
// entry (+0x14, 0x34 each) with no pool (-1). The record gets the bank (+0xE4), type (+0xE0), the placement matrix
// scaled by the model's scale (+0x9C), cleared timers (+8 / +0xC) and its per-effect data (bank +8, size +0xC).
// Returns 1, or 0 when nothing was added.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define SFX 0x801F7D64u

extern "C" void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy

extern "C" int func_800BAAF8(uint32_t type, uint32_t model, uint32_t bank, uint32_t *mtx, void *data, int pooled) {
    uint32_t pool = 0, pool_idx = 0;
    if (type == 0xFFFF)
        return 0;
    uint32_t n = W(SFX + 0x28);
    if (n >= W(0x801888B0u))
        return 0;
    W(SFX + 0x28) = n + 1;
    uint32_t off = n * 0xE8;
    if (pooled) {
        uint32_t count = W(SFX + 0x30);
        if (count != 0) {
            uint32_t p = W(SFX + 0x38);
            uint32_t k = 0;
            do {
                if (W(p + 4) == model && W(p) == bank) {
                    pool = p;
                    pool_idx = k;
                }
                k++;
                p += 0x20;
            } while (k < count && pool == 0);
        }
        if (pool == 0 || W(pool + 0x14) == 0) {
            W(SFX + 0x28) = W(SFX + 0x28) - 1;
            return 0;
        }
        W(W(SFX + 0x10) + off + 0xDC) = pool_idx;
    } else {
        W(W(SFX + 0x10) + off + 0xDC) = 0xFFFFFFFF;
    }
    uint32_t mdl = model * 0x34;
    W(W(SFX + 0x10) + off + 0xE4) = bank;
    W(W(SFX + 0x10) + off + 0xE0) = type;
    uint32_t e = W(SFX + 0x10) + off;
    float scale = F(mdl + W(bank + 0x14) + 0x2C);
    for (int k = 0; k < 0x40; k += 4)
        W(e + 0x9C + k) = mtx[k / 4];
    for (int k = 0; k < 0x30; k += 4)
        F(e + 0x9C + k) = F(e + 0x9C + k) * scale;
    W(W(SFX + 0x10) + off + 8) = 0;
    W(W(SFX + 0x10) + off + 0xC) = 0;
    if (pooled) {
        uint32_t flags = W(pool + 0x18);
        uint32_t i = 0;
        while (B(flags + i) != 0)
            i++;
        B(flags + i) = 1;
        W(W(SFX + 0x10) + off) = W(pool + 0x1C) + i * W(pool + 0xC);
        uint32_t size = W(pool + 0xC);
        uint32_t hdr = W(pool + 0x10);
        uint32_t src = W(W(mdl + W(bank + 0x14) + 0x20));
        func_800827D0((void *)(W(pool + 0x1C) + (i * size + hdr)), (void *)src, size - hdr);
        W(pool + 0x14) = W(pool + 0x14) - 1;
    } else {
        W(W(SFX + 0x10) + off) = W(bank + 0x14) + mdl;
    }
    uint32_t dbank = W(SFX + 8);
    if (dbank != 0 && data != 0) {
        uint32_t size = H(SFX + 0xC);
        func_800827D0((void *)(dbank + size * n), data, size);
    }
    return 1;
}
