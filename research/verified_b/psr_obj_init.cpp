// PSR object system init (0x800AECB0). From the PSR configuration (0x80188884: +0x38 object count, also used as the
// effect count, read through its absolute address 0x801888BC; +0x3C matrices per object) it allocates and clears the object table (0x28 bytes each, at
// 0x80188640), allocates the matrix pool and gives each object its slice (+0x24), runs 0x800AEBD4, resets the
// effect count (0x80188638), allocates the effect table (0x13C each, at 0x8018863C) and runs 0x800B2384.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define CFG 0x80188884u
#define OBJECTS W(0x80188640u)
#define EFFECT_COUNT W(0x80188638u)
#define EFFECTS W(0x8018863Cu)

extern "C" {
void *func_800B9E80(uint32_t size, int align, int flags);        // PSR_Malloc
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_800AEBD4(void);
void func_800B2384(void);
}

extern "C" void func_800AECB0(void) {
    OBJECTS = (uint32_t)func_800B9E80(W(CFG + 0x38) * 0x28, 0x10, 0);
    func_80082874((void *)OBJECTS, 0, W(CFG + 0x38) * 0x28);
    uint32_t mats = (uint32_t)func_800B9E80(W(CFG + 0x38) * (W(CFG + 0x3C) << 6), 0x10, 0);
    uint32_t obj = OBJECTS + 0x24;
    for (uint32_t i = 0; i < W(CFG + 0x38); i++, obj += 0x28)
        W(obj) = mats + ((i * W(CFG + 0x3C)) << 6);
    func_800AEBD4();
    EFFECT_COUNT = 0;
    EFFECTS = (uint32_t)func_800B9E80(W(0x801888BCu) * 0x13C, 0x10, 0);
    func_800B2384();
}
