#include "types.h"

extern "C" void func_800CCB28(void *resource, u32 mode);

extern "C" void func_800C4470(void *object) {
    if (object != 0) {
        void *resource = *(void **)((u8 *)object + 4);
        if (resource != 0) {
            func_800CCB28(resource, 1);
        }
    }
}
