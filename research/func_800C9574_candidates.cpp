#include <stdint.h>

extern "C" int32_t func_800C9574(uint32_t *error_out, uint32_t argument1,
                                  uint32_t argument2, uint32_t argument3) {
    volatile uint32_t *last_error =
        reinterpret_cast<volatile uint32_t *>(0x80259F48u);
    *last_error = 0;
    using Open = int32_t (*)(uint32_t, uint32_t, uint32_t);
    const Open open = reinterpret_cast<Open>(0x800C78B8u);
    const int32_t result = open(argument1, argument2, argument3);
    if (result == -1) {
        const uint32_t error = *last_error;
        if (error != 0) {
            *error_out = error;
        }
    }
    return result;
}
