#include <stdint.h>

// State-6 component update at the entry of func_80031FBC's physics branch.
extern "C" void Func80031FBCState6VectorOffset(void *object) {
    uint8_t *bytes = static_cast<uint8_t *>(object);
    uint32_t subobject = *reinterpret_cast<uint32_t *>(bytes + 0x1B94);
    uint8_t flags = *reinterpret_cast<uint8_t *>(static_cast<uintptr_t>(subobject) + 0x7A);
    const uint32_t axis = flags & 7;
    if (axis == 0 || axis > 3)
        return;
    int32_t offset;
    switch (flags >> 6) {
    case 0: offset = 2; break;
    case 1: offset = 15; break;
    case 2: offset = 30; break;
    default: offset = 0; break;
    }
    if ((flags & 0x18) == 0)
        offset = -offset;
    volatile float *vector = reinterpret_cast<volatile float *>(bytes + 0x1B78);
    vector[0] = axis == 1 ? vector[0] + static_cast<float>(offset) : 0.0f;
    vector[1] = axis == 2 ? vector[1] + static_cast<float>(offset) : 0.0f;
    vector[2] = axis == 3 ? vector[2] + static_cast<float>(offset) : 0.0f;
}
