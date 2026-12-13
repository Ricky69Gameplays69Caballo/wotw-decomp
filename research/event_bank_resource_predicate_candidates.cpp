#include <stdint.h>

extern "C" int32_t func_800C4C84(int32_t resource);

extern "C" int32_t func_800C4220(int32_t resource) {
    if (*reinterpret_cast<volatile int32_t *>(0x80249730u) == 0)
        return 0;

    const int32_t index = func_800C4C84(resource);
    if (index < 0)
        return 0;

    const uintptr_t record = 0x8020741Cu + static_cast<uint32_t>(index) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(record + 0x5Cu) == 0)
        return 0;

    const uint32_t resource_type =
        *reinterpret_cast<volatile uint32_t *>(record);
    const uintptr_t availability = 0x80208D1Cu + resource_type * 4u;
    return *reinterpret_cast<volatile uint32_t *>(availability) != 0;
}
