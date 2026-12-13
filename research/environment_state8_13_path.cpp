#include <stdint.h>

// States 8 and 13 age their component parameters by four ticks. When the
// countdown remains active, update the selected component count's six float
// arrays and clamp the first accumulator to the original lower limit.
extern "C" void Func80031FBCState8And13ComponentsPath(void *environment) {
    using DeactivateObject = void (*)(void *, uint32_t);
    DeactivateObject deactivate = reinterpret_cast<DeactivateObject>(0x80030E00u);
    volatile float *component_delta = reinterpret_cast<volatile float *>(0x801A5C20u);
    volatile float *component_limit = reinterpret_cast<volatile float *>(0x800F37E8u);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        const uint8_t state = object[0x1BA4];
        if (state == 8 || state == 13) {
            uint8_t timer = object[0x1BAC];
            timer = timer > 4 ? static_cast<uint8_t>(timer - 4) : 0;
            object[0x1BAC] = timer;
            if (timer == 0) {
                deactivate(environment, index);
            } else {
                const uint8_t *subobject = reinterpret_cast<const uint8_t *>(
                    static_cast<uintptr_t>(*reinterpret_cast<uint32_t *>(object + 0x1B94)));
                const uint32_t component_count = subobject[state == 8 ? 0x80 : 0x81];
                for (uint32_t component = 0; component < component_count; ++component) {
                    const uint32_t offset = component * 12;
                    float *first = reinterpret_cast<float *>(object + 0x1924 + offset);
                    *first += *component_delta;
                    if (*first < *component_limit)
                        *first = *component_limit;
                    *reinterpret_cast<float *>(object + 0x19B0 + offset) +=
                        *reinterpret_cast<float *>(object + 0x1920 + offset);
                    *reinterpret_cast<float *>(object + 0x19B4 + offset) += *first;
                    *reinterpret_cast<float *>(object + 0x19B8 + offset) +=
                        *reinterpret_cast<float *>(object + 0x1928 + offset);
                    *reinterpret_cast<float *>(object + 0x1A40 + offset) +=
                        *reinterpret_cast<float *>(object + 0x1AD0 + offset);
                    *reinterpret_cast<float *>(object + 0x1A48 + offset) +=
                        *reinterpret_cast<float *>(object + 0x1AD8 + offset);
                }
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}
