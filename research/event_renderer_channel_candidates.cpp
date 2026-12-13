#include <stdint.h>

extern "C" void func_800C03A8(const char *format, ...);
extern "C" int32_t func_800C4C84(int32_t resource);
extern "C" void func_800C5A78(void *target, uint32_t value);

extern "C" void func_800C5634(int32_t channel, float value) {
    if (*reinterpret_cast<volatile int32_t *>(0x80249730u) == 0)
        return;

    func_800C03A8(reinterpret_cast<const char *>(0x800F98F8u));
    const int32_t index = func_800C4C84(channel);
    if (index < 0)
        return;

    const uintptr_t record = 0x8020741Cu + static_cast<uint32_t>(index) * 0x64u;
    if (*reinterpret_cast<volatile uint32_t *>(record + 0x5Cu) == 0)
        return;

    const int32_t intensity = static_cast<int32_t>((value - 1.0f) * 1200.0f);
    const uintptr_t color_table = 0x80204E1Cu;
    const uint32_t primary = *reinterpret_cast<volatile uint32_t *>(record);
    func_800C5A78(reinterpret_cast<void *>(color_table + primary * 0x98u),
                  static_cast<uint32_t>(intensity));

    const int32_t secondary = *reinterpret_cast<volatile int32_t *>(record + 4u);
    if (secondary >= 0)
        func_800C5A78(reinterpret_cast<void *>(color_table +
                          static_cast<uint32_t>(secondary) * 0x98u),
                      static_cast<uint32_t>(intensity));
}
