// GNU libstdc++ global constructor / destructor thunks (0x800DC590 / 0x800DC5BC) for the unit whose
// __static_initialization_and_destruction_0 is 0x800DC2D0.
#include <stdint.h>

extern "C" {
void func_800DC2D0(int initialize, int priority);

void func_800DC590(void) {
    func_800DC2D0(1, 0xFFFF);
}

void func_800DC5BC(void) {
    func_800DC2D0(0, 0xFFFF);
}
}
