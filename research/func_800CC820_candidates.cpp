#include <stdint.h>

// Initialize the fixed-size front-end widget record used by the menu runtime.
extern "C" void func_800CC820(void *record) {
    uint8_t *bytes = static_cast<uint8_t *>(record);
    *reinterpret_cast<uint16_t *>(bytes + 0x146) = 0;
    *reinterpret_cast<uint16_t *>(bytes + 0x16E) = 0;
    *reinterpret_cast<uint32_t *>(bytes + 0x01C) = 0xA4;
    *reinterpret_cast<uint32_t *>(bytes + 0x028) = 0;
    *reinterpret_cast<uint32_t *>(bytes + 0x024) = 0;
    *reinterpret_cast<uint32_t *>(bytes + 0x030) =
        static_cast<uint32_t>(reinterpret_cast<uintptr_t>(bytes + 0x034));
    *reinterpret_cast<uint16_t *>(bytes + 0x184) = 0;
    *reinterpret_cast<uint16_t *>(bytes + 0x182) = 0;
    *reinterpret_cast<uint16_t *>(bytes + 0x180) = 0;
    *reinterpret_cast<uint16_t *>(bytes + 0x17E) = 0;
    *reinterpret_cast<uint16_t *>(bytes + 0x17C) = 0;
    *reinterpret_cast<uint16_t *>(bytes + 0x1F2) = 0;
}
