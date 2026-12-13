#include <stdint.h>

static volatile uint32_t *const g_records_base =
    reinterpret_cast<volatile uint32_t *>(0x801F933Cu);
static volatile uint32_t *const g_scan_left =
    reinterpret_cast<volatile uint32_t *>(0x801F92ACu);
static volatile uint32_t *const g_left_record =
    reinterpret_cast<volatile uint32_t *>(0x801F92A8u);
static volatile uint32_t *const g_scan_right =
    reinterpret_cast<volatile uint32_t *>(0x801F92B0u);
static volatile uint32_t *const g_swap_temp =
    reinterpret_cast<volatile uint32_t *>(0x801F92B4u);

static inline volatile uint32_t *record_at(uint32_t index) {
    return reinterpret_cast<volatile uint32_t *>(
        static_cast<uintptr_t>(*g_records_base) + index * 8u);
}

static inline void swap_records(volatile uint32_t *left,
                                volatile uint32_t *right) {
    g_swap_temp[0] = left[0];
    g_swap_temp[1] = left[1];
    left[0] = right[0];
    left[1] = right[1];
    right[0] = g_swap_temp[0];
    right[1] = g_swap_temp[1];
}

extern "C" uint32_t func_800BCD94(uint32_t first, uint32_t last) {
    *g_left_record = *g_records_base + first * 8u;
    *g_scan_left = first;
    *g_scan_right = last;

    if (static_cast<int32_t>(first) < static_cast<int32_t>(last)) {
        for (;;) {
            for (;;) {
                const uint32_t left_index = *g_scan_left;
                if (static_cast<int32_t>(left_index) >
                    static_cast<int32_t>(last))
                    break;
                const float value = *reinterpret_cast<volatile float *>(
                    static_cast<uintptr_t>(*g_records_base) +
                    left_index * 8u + 4u);
                const float pivot = *reinterpret_cast<volatile float *>(
                    static_cast<uintptr_t>(*g_left_record) + 4u);
                if (!(value <= pivot))
                    break;
                *g_scan_left = left_index + 1u;
            }

            for (;;) {
                const uint32_t right_index = *g_scan_right;
                if (static_cast<int32_t>(right_index) <=
                    static_cast<int32_t>(first))
                    break;
                const float value = *reinterpret_cast<volatile float *>(
                    static_cast<uintptr_t>(*g_records_base) +
                    right_index * 8u + 4u);
                const float pivot = *reinterpret_cast<volatile float *>(
                    static_cast<uintptr_t>(*g_left_record) + 4u);
                if (!(value > pivot))
                    break;
                *g_scan_right = right_index - 1u;
            }

            const uint32_t left_index = *g_scan_left;
            const uint32_t right_index = *g_scan_right;
            if (static_cast<int32_t>(left_index) >=
                static_cast<int32_t>(right_index))
                break;
            swap_records(record_at(left_index), record_at(right_index));
        }
    }

    const uint32_t partition = *g_scan_right;
    swap_records(record_at(first), record_at(partition));
    return partition;
}
