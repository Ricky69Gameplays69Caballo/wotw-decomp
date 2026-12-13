#include <stdint.h>

static volatile uint32_t *const g_list_counts =
    reinterpret_cast<volatile uint32_t *>(0x80188810u);
static volatile uint32_t *const g_list0 =
    reinterpret_cast<volatile uint32_t *>(0x8018882Cu);
static volatile uint32_t *const g_list4 =
    reinterpret_cast<volatile uint32_t *>(0x80188830u);
static volatile uint32_t *const g_list2 =
    reinterpret_cast<volatile uint32_t *>(0x80188834u);
static volatile uint32_t *const g_special_list =
    reinterpret_cast<volatile uint32_t *>(0x80188838u);
static volatile uint32_t *const g_list1 =
    reinterpret_cast<volatile uint32_t *>(0x801F7BCCu);
static volatile uint32_t *const g_parent_fallback =
    reinterpret_cast<volatile uint32_t *>(0x80188730u);

static void add_pointer(volatile uint32_t *count, volatile uint32_t *array,
                        uint32_t object, uint32_t stride) {
    uint32_t index = *count;
    *reinterpret_cast<volatile uint32_t *>(
        reinterpret_cast<uintptr_t>(array) + index * stride) = object;
    *count = index + 1;
}

// Models PSR_ClipAndAddObjectToRenderList's queue selection block.
extern "C" uint32_t PSRRenderListClassifyRecordPath(void *record) {
    uint8_t *bytes = static_cast<uint8_t *>(record);
    uint32_t object = *reinterpret_cast<uint32_t *>(bytes);
    uint32_t record_address = static_cast<uint32_t>(reinterpret_cast<uintptr_t>(bytes));
    uint8_t actor_flags = *reinterpret_cast<uint8_t *>(
        static_cast<uint8_t *>(reinterpret_cast<void *>(object)) + 0x30);
    if (*reinterpret_cast<uint32_t *>(bytes + 0x94) == 0)
        *reinterpret_cast<volatile uint32_t *>(bytes + 0x98) = *g_parent_fallback;

    if (actor_flags & 2) {
        if (g_list_counts[2] != 3000)
            add_pointer(g_list_counts + 2, reinterpret_cast<volatile uint32_t *>(*g_list2), record_address, 4);
        return 1;
    }

    uint32_t record_flags = *reinterpret_cast<uint32_t *>(bytes + 0x0C);
    if (record_flags & 0x08000000) {
        add_pointer(g_list_counts + 5, reinterpret_cast<volatile uint32_t *>(*g_special_list), record_address, 4);
        return 1;
    }

    if (actor_flags & 1) {
        if (g_list_counts[1] != 3000)
            add_pointer(g_list_counts + 1, reinterpret_cast<volatile uint32_t *>(*g_list1), record_address, 8);
    }

    uint32_t slot = (*reinterpret_cast<uint8_t *>(bytes + 0x90) == 0) ? 4 : 0;
    if (g_list_counts[slot] != 3000) {
        volatile uint32_t *array = slot == 4 ? g_list4 : g_list0;
        add_pointer(g_list_counts + slot, array ? reinterpret_cast<volatile uint32_t *>(*array) : 0, record_address, 4);
    }
    return 1;
}

