#include <stdint.h>

extern "C" uint32_t func_800C84BC(uint32_t argument) {
    using Dispatch = uint32_t (*)(uint32_t, uint32_t);
    const Dispatch dispatch = reinterpret_cast<Dispatch>(0x800C8434u);
    const uint32_t context =
        *reinterpret_cast<const volatile uint32_t *>(0x802594CCu);
    return dispatch(context, argument);
}
