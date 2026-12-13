#include "types.h"

extern "C" {
void PSR_BeforeMemoryFree(void);
void PSR_AfterMemoryFree(void);
void PSR_SFX_InitSpecialEffects(u32 effect_count, u32 pool_size);

void APP_ResetMemHeap__Fv(void) {
    PSR_BeforeMemoryFree();
    *reinterpret_cast<volatile u32 *>(0x800FCCA4u) = 0;
    PSR_AfterMemoryFree();
    PSR_SFX_InitSpecialEffects(0x34, 0x64);
}
}
