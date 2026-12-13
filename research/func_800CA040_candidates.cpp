#include <stdint.h>

extern "C" void func_800CA040(uint32_t argument) {
    using RegisterVersion = void (*)(uint32_t);
    using Initialize = void (*)(void);
    using InitializeWithArgument = void (*)(uint32_t);
    const uint32_t version =
        *reinterpret_cast<const volatile uint32_t *>(0x80259888u);
    reinterpret_cast<RegisterVersion>(0x80088F94u)(version);
    reinterpret_cast<Initialize>(0x800CA14Cu)();
    reinterpret_cast<Initialize>(0x800CC860u)();
    reinterpret_cast<Initialize>(0x800CBD84u)();
    reinterpret_cast<Initialize>(0x800CA5B0u)();
    reinterpret_cast<Initialize>(0x800CB138u)();
    reinterpret_cast<InitializeWithArgument>(0x800CB544u)(argument);
}
