// GNU libstdc++ (GCC 2.95) time-facet name table setup (0x800DF790) and an ISO-week helper (0x800DFD70).
// 0x800DF790 appends C strings, character by character through a back_insert_iterator (SGI string push_back: grow with
// reserve(size + max(size, 1)) when full, keep a NUL after the end), into the facet's string members: 14 day names
// (14-byte table at 0x800FB011) at +0x00.., 24 month names (24-byte table at 0x800FB0D5) at +0xE0.., and the strings
// at 0x800FAF9C / 0x800FAFA0 / 0x800FAFA4 / 0x800FAFB0 / 0x800FAFBC into +0x260 / +0x270 / +0x280 / +0x290 / +0x2A0.
// 0x800DFD70 returns yday - ((yday - wday + 382) % 7) + 3.
#include <stdint.h>

#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80082B58(uint32_t s);              // strlen
void func_800ADEB0(uint32_t str, uint32_t n);    // reserve

static inline void append(uint32_t dst, uint32_t src) {
    int32_t n = (int32_t)func_80082B58(src);
    for (; n > 0; n--) {
        volatile uint8_t c = B(src);
        uint32_t e = W(dst + 4);
        if (e + 1 == W(dst + 0xC)) {
            uint32_t sz = e - W(dst);
            func_800ADEB0(dst, sz + (sz >= 1 ? sz : 1));
        }
        src++;
        B(W(dst + 4) + 1) = 0;
        B(W(dst + 4)) = c;
        W(dst + 4) = W(dst + 4) + 1;
    }
}

void func_800DF790(uint32_t self) {
    for (uint32_t i = 0; i < 14; i++)
        append(self + i * 16, 0x800FB011u + i * 14);
    for (uint32_t i = 0; i < 24; i++)
        append(self + 0xE0 + i * 16, 0x800FB0D5u + i * 24);
    append(self + 0x260, 0x800FAF9Cu);
    append(self + 0x270, 0x800FAFA0u);
    append(self + 0x280, 0x800FAFA4u);
    append(self + 0x290, 0x800FAFB0u);
    append(self + 0x2A0, 0x800FAFBCu);
}

int32_t func_800DFD70(int32_t yday, int32_t wday) {
    return yday - (yday - wday + 0x17E) % 7 + 3;
}
}
