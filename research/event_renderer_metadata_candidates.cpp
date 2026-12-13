#include <stdint.h>

extern "C" void func_800C03A8(const char *format, ...);
extern "C" int32_t func_800C4C84(int32_t resource);

extern "C" void func_800C57C0(int32_t resource, uint32_t tag,
                               const float *vector) {
    if (*reinterpret_cast<volatile int32_t *>(0x80249730u) == 0)
        return;
    func_800C03A8(reinterpret_cast<const char *>(0x800F99B0u));
    const int32_t index = func_800C4C84(resource);
    if (index < 0)
        return;
    const uintptr_t record = 0x8020741Cu + static_cast<uint32_t>(index) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(record + 0x5Cu) == 0)
        return;
    *reinterpret_cast<volatile float *>(record + 0x14u) = vector[0];
    *reinterpret_cast<volatile float *>(record + 0x18u) = vector[1];
    *reinterpret_cast<volatile uint32_t *>(record + 0x2Cu) = tag;
    *reinterpret_cast<volatile float *>(record + 0x1Cu) = vector[2];
    *reinterpret_cast<volatile uint32_t *>(record + 0x50u) = 0;
}
