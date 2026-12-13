// GNU libstdc++ global constructor / destructor thunks (0x800DF738 / 0x800DF764) for the numpunct unit, calling its
// __static_initialization_and_destruction_0 (0x800DF57C) with priority 0xFFFF.
#include <stdint.h>

extern "C" {
void func_800DF57C(int initialize, int priority);

void func_800DF738(void) {
    func_800DF57C(1, 0xFFFF);
}

void func_800DF764(void) {
    func_800DF57C(0, 0xFFFF);
}
}
