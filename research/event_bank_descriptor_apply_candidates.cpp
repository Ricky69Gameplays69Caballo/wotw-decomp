#include <stdint.h>

extern "C" float func_800BEC64(float minimum, float maximum);
extern "C" void func_800C5634(uint32_t channel, float value);
extern "C" void func_800BEAA8(void *animation_state);

extern "C" void func_800BEDA4(void *object_pointer) {
    volatile uint8_t *const object =
        static_cast<volatile uint8_t *>(object_pointer);
    const uint32_t descriptor_address = *reinterpret_cast<volatile uint32_t *>(
        const_cast<uint8_t *>(object) + 0x24);
    volatile uint8_t *const descriptor =
        reinterpret_cast<volatile uint8_t *>(
            static_cast<uintptr_t>(descriptor_address));
    const uint32_t channel_count = *reinterpret_cast<volatile uint32_t *>(
        const_cast<uint8_t *>(object) + 0x6C);
    const float sentinel = 1.0f;

    const float first_low = *reinterpret_cast<volatile float *>(descriptor + 0x1C);
    const float first_high = *reinterpret_cast<volatile float *>(descriptor + 0x20);
    const float first = (first_low == sentinel && first_high == sentinel)
        ? sentinel : func_800BEC64(first_low, first_high);
    *reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) + 0x120) = first;

    for (uint32_t i = 0; i < channel_count; ++i) {
        const uint32_t offset = i * 4u;
        const uint32_t render_state = *reinterpret_cast<volatile uint32_t *>(
            const_cast<uint8_t *>(object) + 0x18);
        const uint32_t channel = *reinterpret_cast<volatile uint32_t *>(
            static_cast<uint8_t *>(reinterpret_cast<void *>(
                static_cast<uintptr_t>(render_state))) + 0x2C + offset);
        const float weight = *reinterpret_cast<volatile float *>(
            static_cast<uint8_t *>(reinterpret_cast<void *>(
                static_cast<uintptr_t>(render_state))) + 0x120 + offset);
        const float base = *reinterpret_cast<volatile float *>(
            static_cast<uint8_t *>(reinterpret_cast<void *>(
                static_cast<uintptr_t>(render_state))) + 0x11C);
        func_800C5634(channel, base * weight);
    }

    const float second_low = *reinterpret_cast<volatile float *>(descriptor + 0x0C);
    const float second_high = *reinterpret_cast<volatile float *>(descriptor + 0x10);
    const float second = (second_low == sentinel && second_high == sentinel)
        ? sentinel : func_800BEC64(second_low, second_high);
    *reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) + 0xDC) = second;

    const uint32_t render_state = *reinterpret_cast<volatile uint32_t *>(
        const_cast<uint8_t *>(object) + 0x18);
    func_800BEAA8(reinterpret_cast<void *>(static_cast<uintptr_t>(render_state)));
}
