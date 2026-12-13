// Front-end card message pick (0x8001FC18): sets the "no card" flag (+0x6164) from the card probe (0x8001F840) and
// copies the matching message (0x80173D74 / 0x80173D94) into the text buffer (+0x6110).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_8001F840(void *self);
void func_80010660(void *dst, const char *src);

void func_8001FC18(uint8_t *self) {
    if (func_8001F840(self) == 0) {
        W((uint32_t)self + 0x6164) = 1;
        func_80010660(self + 0x6110, (const char *)0x80173D74u);
    } else {
        W((uint32_t)self + 0x6164) = 0;
        func_80010660(self + 0x6110, (const char *)0x80173D94u);
    }
}
}
