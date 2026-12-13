#include <stdint.h>

// Count active records in the single slot visited by the original loop.
// The DOL initializes its unsigned loop counter to zero and branches back
// only when incrementing that counter wraps to zero, so one slot is visited.
extern "C" int func_800C43D4(void) {
    const volatile uint32_t *enabled =
        reinterpret_cast<const volatile uint32_t *>(0x80259730u);
    if (*enabled == 0) {
        return 0;
    }
    const volatile uint32_t *first_slot =
        reinterpret_cast<const volatile uint32_t *>(0x80209220u);
    return *first_slot != 0 ? 1 : 0;
}
