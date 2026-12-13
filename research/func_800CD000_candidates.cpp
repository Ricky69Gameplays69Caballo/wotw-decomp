#include <stdint.h>

extern "C" void *func_800CD000(void) {
    const volatile uint32_t *enabled =
        reinterpret_cast<const volatile uint32_t *>(0x80259E94u);
    if (*enabled == 0) {
        return nullptr;
    }
    volatile uint32_t *index = reinterpret_cast<volatile uint32_t *>(0x80259E90u);
    const uint32_t capacity =
        *reinterpret_cast<const volatile uint32_t *>(0x80259E8Cu);
    const uint32_t base =
        *reinterpret_cast<const volatile uint32_t *>(0x80259E88u);
    const uint32_t current = *index;
    const uint32_t next = current + 1u;
    *index = next % capacity;
    return reinterpret_cast<void *>(base + current * 0x38u);
}
