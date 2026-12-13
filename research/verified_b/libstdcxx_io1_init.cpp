// GNU libstdc++ global constructor / destructor thunks for the basic_file translation unit (0x800D434C / 0x800D4378):
// both call __static_initialization_and_destruction_0 (0x800D4238) with priority 0xFFFF.
#include <stdint.h>

extern "C" {
void func_800D4238(int initialize, int priority);

void func_800D434C(void) {   // global constructors for this unit
    func_800D4238(1, 0xFFFF);
}

void func_800D4378(void) {   // global destructors for this unit
    func_800D4238(0, 0xFFFF);
}

}
