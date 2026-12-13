// PSR special effects setup, on the effect state at 0x801F7D64 and the PSR configuration at 0x80188884 (+0x24 emitter
// count, +0x28 particle count, +0x2C effect count, +0x34 trail count). 0x800BA478 allocates the particle records
// (0x1C each, +0x18), the particle free list (+0x14), the effect records (0xE8 each, +0x10), the emitters (32 bytes
// each, +0x1C; +0x20 cleared) and the trails (+0x38). PSR_SFX_InitSpecialEffects (0x800BA52C) allocates the game's
// effect banks (a templates of particle-count words at +0, b templates of effect-count words at +8), records the
// bank sizes (+4 / +0xC), resets the counters and clears the emitters, free list and effects, seeding the free list
// with the particle count.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define CFG 0x80188884u
#define SFX 0x801F7D64u

extern "C" {
void *func_800B9E80(uint32_t size, int align, int flags);        // PSR_Malloc
void *func_80082874(void *p, int c, uint32_t n);                // memset
}

extern "C" void func_800BA478(void) {
    W(SFX + 0x18) = (uint32_t)func_800B9E80(W(CFG + 0x28) * 0x1C, 0x10, 0);
    W(SFX + 0x14) = (uint32_t)func_800B9E80(W(CFG + 0x28) << 2, 0x10, 0);
    W(SFX + 0x10) = (uint32_t)func_800B9E80(W(CFG + 0x2C) * 0xE8, 0x10, 0);
    W(SFX + 0x1C) = (uint32_t)func_800B9E80(W(CFG + 0x24) << 5, 0x10, 0);
    W(SFX + 0x20) = 0;
    W(SFX + 0x38) = (uint32_t)func_800B9E80(W(CFG + 0x34) << 5, 4, 0);
}

extern "C" void func_800BA52C(uint32_t templates, uint32_t effects) {
    if (templates != 0)
        W(SFX + 0) = (uint32_t)func_800B9E80(templates * W(CFG + 0x28), 4, 0);
    if (effects != 0)
        W(SFX + 8) = (uint32_t)func_800B9E80(effects * W(CFG + 0x2C), 4, 0);
    H(SFX + 4) = templates;
    H(SFX + 0xC) = effects;
    W(SFX + 0x20) = 0;
    W(SFX + 0x28) = 0;
    W(SFX + 0x2C) = 0;
    W(SFX + 0x30) = 0;
    func_80082874((void *)W(SFX + 0x1C), 0, W(CFG + 0x24) << 5);
    func_80082874((void *)W(SFX + 0x14), 0, W(CFG + 0x28) << 2);
    func_80082874((void *)W(SFX + 0x10), 0, W(CFG + 0x2C) * 0xE8);
    H(W(SFX + 0x14) + 2) = H(CFG + 0x2A);
    W(SFX + 0x24) = 0;
}
