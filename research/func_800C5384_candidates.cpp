#include "types.h"

extern "C" {
u32 func_800CCFF8(void);
u32 func_800C5354(void);
u32 func_800CCFF0(void);

u32 func_800C5384(void) {
    u32 previous_state = func_800CCFF8();
    func_800C5354();
    func_800CCFF0();
    return previous_state;
}
}
