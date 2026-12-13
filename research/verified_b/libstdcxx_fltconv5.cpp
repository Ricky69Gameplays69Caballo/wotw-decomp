// GNU libstdc++ (GCC 2.95) num_get conversion helpers (0x800DEAB0 float, 0x800DEAE8 double, 0x800DEB1C long double):
// parse the collected string (its begin pointer is the first word of the SGI string) and store the value.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
double func_800DE66C(uint32_t s);
double func_800DE888(uint32_t s);

void func_800DEAB0(uint32_t str, uint32_t v) {
    *(volatile float *)v = (float)func_800DE66C(W(str));
}

void func_800DEAE8(uint32_t str, uint32_t v) {
    *(volatile double *)v = func_800DE66C(W(str));
}

void func_800DEB1C(uint32_t str, uint32_t v) {
    *(volatile double *)v = func_800DE888(W(str));
}
}
