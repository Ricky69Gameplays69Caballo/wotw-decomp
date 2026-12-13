#include <stdint.h>

extern "C" void func_800ABF90(void) {
    using InitializeHeap = void (*)(uint32_t);
    using RegisterResource = void (*)(uint32_t, const void *);
    using InitializeScreen = void (*)(uint32_t);
    reinterpret_cast<InitializeHeap>(0x8008B428u)(0x00008000u);
    reinterpret_cast<RegisterResource>(0x8008B0ACu)(
        0x19u, reinterpret_cast<const void *>(0x800ABF40u));
    reinterpret_cast<InitializeScreen>(0x8008B4B0u)(0x40u);
}
