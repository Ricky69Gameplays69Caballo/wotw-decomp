#include <stdint.h>

extern "C" float func_800BEC64(float minimum, float maximum);
extern "C" void func_800C5634(uint32_t channel, float value);
extern "C" void func_800C5590(uint32_t channel, float scale);

extern "C" void func_800BEB24(void *object_pointer, uint32_t descriptor_index,
                                int32_t channel) {
    volatile uint8_t *const object =
        static_cast<volatile uint8_t *>(object_pointer);
    const uint32_t descriptor_address =
        *reinterpret_cast<volatile uint32_t *>(
            *reinterpret_cast<volatile uint32_t *>(
                const_cast<uint8_t *>(object) + 8) + 0x7Cu) +
        descriptor_index * 0x24u;
    uint32_t channel_index = 0xFFFFFFFFu;
    const uint32_t channel_count = *reinterpret_cast<volatile uint32_t *>(
        const_cast<uint8_t *>(object) + 0x6Cu);

    for (uint32_t i = 0; i < channel_count; ++i) {
        if (*reinterpret_cast<volatile int32_t *>(
                const_cast<uint8_t *>(object) + 0x2Cu + i * 4u) == channel) {
            channel_index = i;
            break;
        }
    }
    if (channel_index == 0xFFFFFFFFu) {
        __asm__ volatile("mr 3, %0" : : "r"(object_pointer) : "r3");
        return;
    }

    volatile uint8_t *const descriptor =
        reinterpret_cast<volatile uint8_t *>(
            static_cast<uintptr_t>(descriptor_address));
    const float sentinel = 1.0f;
    const float first_low = *reinterpret_cast<volatile float *>(descriptor + 0x1C);
    const float first_high = *reinterpret_cast<volatile float *>(descriptor + 0x20);
    const float first = (first_low == sentinel && first_high == sentinel)
        ? sentinel : func_800BEC64(first_low, first_high);
    const float second_low = *reinterpret_cast<volatile float *>(descriptor + 0x0C);
    const float second_high = *reinterpret_cast<volatile float *>(descriptor + 0x10);
    const float second = (second_low == sentinel && second_high == sentinel)
        ? sentinel : func_800BEC64(second_low, second_high);

    *reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) +
                                        0xDC + channel_index * 4u) = second;
    *reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) +
                                        0x120 + channel_index * 4u) = first;
    const uint32_t renderer_data = *reinterpret_cast<volatile uint32_t *>(
        const_cast<uint8_t *>(object) + 0x18);
    const float renderer_value = *reinterpret_cast<volatile float *>(
        static_cast<uint8_t *>(reinterpret_cast<void *>(
            static_cast<uintptr_t>(renderer_data))) + 0x11C) * first;
    func_800C5634(static_cast<uint32_t>(channel), renderer_value);

    const float scale =
        (*reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) + 0x8C) *
         *reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) + 0x7C)) *
        second * *reinterpret_cast<volatile float *>(const_cast<uint8_t *>(object) + 0xD8);
    func_800C5590(static_cast<uint32_t>(channel), scale);
}
