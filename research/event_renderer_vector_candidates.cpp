#include <stdint.h>

extern "C" void func_800C03A8(const char *format, ...);
extern "C" int32_t func_800C4C84(int32_t resource);

extern "C" void func_800C5710(int32_t resource, float x, float y) {
    if (*reinterpret_cast<volatile int32_t *>(0x80249730u) == 0)
        return;
    func_800C03A8(reinterpret_cast<const char *>(0x800F9920u), x, y);
    const int32_t index = func_800C4C84(resource);
    if (index < 0)
        return;
    const uintptr_t record = 0x8020741Cu + static_cast<uint32_t>(index) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(record + 0x5Cu) == 0)
        return;
    const float divisor = *reinterpret_cast<volatile float *>(0x8024971Cu);
    *reinterpret_cast<volatile float *>(record + 8u) = x / divisor;
    *reinterpret_cast<volatile float *>(record + 0x0Cu) = y / divisor;
}
