#include <stdint.h>

extern "C" uint32_t func_800BC4E4(void *record);

static volatile uint32_t *const g_render_enabled = reinterpret_cast<volatile uint32_t *>(0x801887F8u);
static volatile uint32_t *const g_parent_fallback = reinterpret_cast<volatile uint32_t *>(0x80188730u);
static volatile uint32_t *const g_counts = reinterpret_cast<volatile uint32_t *>(0x80188810u);
static volatile uint32_t *const g_list0 = reinterpret_cast<volatile uint32_t *>(0x8018882Cu);
static volatile uint32_t *const g_list4 = reinterpret_cast<volatile uint32_t *>(0x80188830u);
static volatile uint32_t *const g_list2 = reinterpret_cast<volatile uint32_t *>(0x80188834u);
static volatile uint32_t *const g_special = reinterpret_cast<volatile uint32_t *>(0x80188838u);
static volatile uint32_t *const g_list1 = reinterpret_cast<volatile uint32_t *>(0x801F7BCCu);

static void insert(volatile uint32_t *count, uint32_t array, uint32_t record, uint32_t stride) {
    uint32_t index = *count;
    *reinterpret_cast<volatile uint32_t *>(array + index * stride) = record;
    *count = index + 1;
}

extern "C" uint32_t PSR_ClipAndAddObjectToRenderList(uint32_t mode, void *record) {
    (void)mode;
    uint8_t *bytes = static_cast<uint8_t *>(record);
    if (*g_render_enabled != 0) {
        uint8_t *child = *reinterpret_cast<uint8_t **>(bytes + 0x94);
        if (child == 0 || (*reinterpret_cast<uint16_t *>(child + 0xEA) & 0x20) == 0) {
            if (func_800BC4E4(record) != 0)
                return 0;
        }
    }

    if (*reinterpret_cast<uint32_t *>(bytes + 0x94) == 0)
        *reinterpret_cast<volatile uint32_t *>(bytes + 0x98) = *g_parent_fallback;

    uint32_t actor = *reinterpret_cast<uint32_t *>(bytes);
    uint8_t actor_flags = *reinterpret_cast<uint8_t *>(actor + 0x30);
    uint32_t record_address = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(bytes));
    if (actor_flags & 2) {
        if (g_counts[2] != 3000) insert(g_counts + 2, *g_list2, record_address, 4);
        return 1;
    }

    uint32_t record_flags = *reinterpret_cast<uint32_t *>(bytes + 0x0C);
    if (record_flags & 0x08000000) {
        insert(g_counts + 5, *g_special, record_address, 4);
        return 1;
    }
    if (actor_flags & 1) {
        if (g_counts[1] != 3000) insert(g_counts + 1, *g_list1, record_address, 8);
    }
    uint32_t slot = *reinterpret_cast<uint8_t *>(bytes + 0x90) == 0 ? 4 : 0;
    if (g_counts[slot] != 3000)
        insert(g_counts + slot, slot == 4 ? *g_list4 : *g_list0, record_address, 4);
    return 1;
}
