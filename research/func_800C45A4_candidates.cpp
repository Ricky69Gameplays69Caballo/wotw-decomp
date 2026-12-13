#include <stdint.h>

extern "C" void func_800C45A4(void *object) {
    if (object == nullptr) {
        return;
    }
    uint8_t *bytes = static_cast<uint8_t *>(object);
    const uint32_t resource = *reinterpret_cast<const uint32_t *>(bytes + 4);
    if (resource == 0) {
        return;
    }
    using SetActive = void (*)(uint32_t, uint32_t);
    using ReleaseResource = void (*)(uint32_t, uint32_t);
    reinterpret_cast<SetActive>(0x800CCB28u)(resource, 1);
    const uint32_t parameter = *reinterpret_cast<const uint32_t *>(bytes + 0x8C);
    reinterpret_cast<ReleaseResource>(0x800CEC64u)(resource, parameter);
}
