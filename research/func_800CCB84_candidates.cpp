#include <stdint.h>

extern "C" void func_800CCB84(void *record, uint32_t selection) {
    using DisableInterrupts = uint32_t (*)(void);
    using RestoreInterrupts = void (*)(uint32_t);
    const DisableInterrupts disable =
        reinterpret_cast<DisableInterrupts>(0x8008B060u);
    const RestoreInterrupts restore =
        reinterpret_cast<RestoreInterrupts>(0x8008B088u);

    const uint32_t interrupt_state = disable();
    volatile uint8_t *bytes = static_cast<volatile uint8_t *>(record);
    *reinterpret_cast<volatile uint16_t *>(bytes + 0x148) =
        static_cast<uint16_t>(selection);
    volatile uint32_t *flags =
        reinterpret_cast<volatile uint32_t *>(bytes + 0x1C);
    *flags |= 0x08u;
    restore(interrupt_state);
}
