#include "types.h"

extern "C" {
void func_800C198C(const void *source, void *destination, u32 byte_count);

// Copy one fixed 0x100-byte block through the shared cache/range-aware stream
// helper and return the end of the destination block.
u8 *func_800C0DAC(u8 *destination, const u8 *source) {
    func_800C198C(source, destination, 0x100);
    return destination + 0x100;
}
}
