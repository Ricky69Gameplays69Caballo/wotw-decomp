#include "types.h"

extern "C" {

s32 SIGetType(s32 channel);
void func_80092598(s32 type);

// Refresh one controller's normalized type through the SI query and decoder.
void func_800926E4(s32 channel) {
    func_80092598(SIGetType(channel));
}

}
