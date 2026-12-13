#include <stdint.h>

extern "C" void func_800B8B68(uint32_t mode, void *resource);

static volatile uint32_t *const g_registry_count =
    reinterpret_cast<volatile uint32_t *>(0x80188638u);
static volatile uint32_t *const g_registry_records =
    reinterpret_cast<volatile uint32_t *>(0x8018863Cu);

// Submits each populated renderer record to the PSR render list.
extern "C" void func_800B1038(void) {
    uint32_t count = *g_registry_count;
    if (static_cast<int32_t>(count) > 0) {
        uint8_t *record = reinterpret_cast<uint8_t *>(*g_registry_records);
        for (uint32_t i = 0; i < count; ++i) {
            func_800B8B68(0, record);
            record += 0x13C;
        }
    }
    *g_registry_count = 0;
}
