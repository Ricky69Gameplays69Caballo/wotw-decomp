// GNU libstdc++ global constructor / destructor thunks for the fstream translation unit (0x800D65D8 / 0x800D6604):
// both call its __static_initialization_and_destruction_0 (0x800D62A0) with priority 0xFFFF.
#include <stdint.h>

extern "C" {
void func_800D62A0(int initialize, int priority);

void func_800D65D8(void) {
    func_800D62A0(1, 0xFFFF);
}

void func_800D6604(void) {
    func_800D62A0(0, 0xFFFF);
}
}
