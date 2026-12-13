#include <stdint.h>

extern "C" int func_800C94CC(uint32_t *error_out, const char *path) {
    volatile uint32_t *last_error =
        reinterpret_cast<volatile uint32_t *>(0x80259F48u);
    *last_error = 0;
    using Open = int (*)(const char *);
    const Open open = reinterpret_cast<Open>(0x800C7888u);
    const int result = open(path);
    if (result == -1) {
        const uint32_t error = *last_error;
        if (error != 0) {
            *error_out = error;
        }
    }
    return result;
}
