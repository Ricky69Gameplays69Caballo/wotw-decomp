// UNVERIFIED draft. func_80056688 (0x80056688, 24 B; the inventory size of 32900 is overstated): writes a constant float into an 8-byte-stride table of the object.
#include "H_common.h"
extern "C" {
void func_80056688(uint8_t *obj, int index) {
    *reinterpret_cast<float *>(obj + 0xA4 + index * 8) = F32(0x800F0000u + 0x5088u);
}
}
