#include "types.h"

extern "C" s32 func_800CEC8C(void *renderer_resource);
extern "C" s32 func_800CEC64(void *renderer_resource, s32 value);
extern "C" s32 func_800CCB28(void *renderer_resource, s32 enabled);

// Detach a renderer resource from its audio/visibility side effects before
// the owning renderer record is reclaimed.
extern "C" __attribute__((section(".text.func_800C454C")))
void func_800C454C(volatile u8 *renderer_record) {
    if (renderer_record == 0)
        return;
    void *const resource = *(void *volatile *)(renderer_record + 4);
    if (resource == 0)
        return;

    *(volatile s32 *)(renderer_record + 0x8C) = func_800CEC8C(resource);
    func_800CEC64(resource, -10000);
    func_800CCB28(resource, 0);
}
