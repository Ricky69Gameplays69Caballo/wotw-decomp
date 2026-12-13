#include <stdint.h>

extern "C" uint32_t func_800CB93C(uint32_t value) {
    volatile uint32_t *stored_value =
        reinterpret_cast<volatile uint32_t *>(0x80259E30u);
    using DisableInterrupts = uint32_t (*)(void);
    using RestoreInterrupts = void (*)(uint32_t);
    const DisableInterrupts disable =
        reinterpret_cast<DisableInterrupts>(0x8008B060u);
    const RestoreInterrupts restore =
        reinterpret_cast<RestoreInterrupts>(0x8008B088u);

    const uint32_t previous = *stored_value;
    const uint32_t interrupt_state = disable();
    *stored_value = value;
    restore(interrupt_state);
    return previous;
}
