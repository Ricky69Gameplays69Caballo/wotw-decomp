#include <stdint.h>

extern "C" void func_800C5590(uint32_t channel, float scale);

extern "C" void func_800BEAA8(void *object_pointer) {
    volatile uint8_t *const object =
        static_cast<volatile uint8_t *>(object_pointer);
    const uint32_t count = *reinterpret_cast<volatile uint32_t *>(
        const_cast<uint8_t *>(object) + 0x6C);
    const float overall = *reinterpret_cast<volatile float *>(
        const_cast<uint8_t *>(object) + 0x8C);
    const float factor = *reinterpret_cast<volatile float *>(
        const_cast<uint8_t *>(object) + 0x7C);
    const float secondary = *reinterpret_cast<volatile float *>(
        const_cast<uint8_t *>(object) + 0xD8);
    for (uint32_t i = 0; i < count; ++i) {
        const uint32_t offset = i * 4;
        const uint32_t channel = *reinterpret_cast<volatile uint32_t *>(
            const_cast<uint8_t *>(object) + 0x2C + offset);
        const float weight = *reinterpret_cast<volatile float *>(
            const_cast<uint8_t *>(object) + 0xDC + offset);
        const float scale = ((overall * factor) * weight) * secondary;
        func_800C5590(channel, scale);
    }
}
