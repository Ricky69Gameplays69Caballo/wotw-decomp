#include "types.h"

extern "C" {
void func_800ACD40(void *object, u32 flags);

// Install this object's first-stage vtable, then run the shared base setup.
void func_800ACD74(void *object, u32 flags) {
    *(volatile u32 *)object = 0x80191AD8;
    func_800ACD40(object, flags);
}

}
