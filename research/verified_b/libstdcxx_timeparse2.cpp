// libstdc++ (GCC 2.95) time_get helper 0x800E6B90: forwards to the second __match_parallel instantiation (0x800E67F8)
// with a zero fifth argument.
#include <stdint.h>

extern "C" {
uint32_t func_800E67F8(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end, uint32_t z);

uint32_t func_800E6B90(uint32_t beg, uint32_t end, uint32_t names, uint32_t names_end) {
    return func_800E67F8(beg, end, names, names_end, 0);
}
}
