#include <stdint.h>

extern "C" uint32_t func_800C951C(uint32_t error_output, uint32_t argument,
                                  uint32_t *configuration) {
    *reinterpret_cast<volatile uint32_t *>(0x80259F48u) = 0;
    using Configure = uint32_t (*)(uint32_t, uint32_t *);
    const Configure configure = reinterpret_cast<Configure>(0x800C78A8u);
    return configure(argument, configuration);
}
