// String width (0x8000BC6C, func_8000BC6C): measures a string like the renderer in fonts_render_string.cpp advances
// its pen: glyph width plus spacing, the blank width for characters without a glyph, button icons (0x08 + letter,
// upper case doubled), and 0x07 + colour digit skipped. Used by TJ_RenderFormattedString (fonts_formatted_text.cpp).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
uint32_t func_800B6A98(void);                                              // screen height
int func_80010378(uint8_t *icon);                                          // icon height in texels
float func_800101D0(uint8_t *icon, float scale);                          // icon width at a scale
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" float func_8000BC6C(uint8_t *font, const uint8_t *str, float size) {
    float width = F(0x800F0D44u);
    int i = 0;
    uint32_t fonts = W(MGR + 0x514);
    uint8_t *icons = (uint8_t *)(fonts + 0x2E84);
    if ((uint32_t)font == fonts + 0x92C)
        icons = (uint8_t *)(fonts + 0x1B54);
    float scale = size / (float)(int)H(font + 0x900);
    uint32_t c = str[0];
    if (c == 0)
        return width;
    uint8_t *icon = icons + 0x58;
    do {
        if (c == 8) {
            i++;
            int big = 0;
            uint32_t k = str[i];
            if (k == 'S' || k == 'T' || k == 'D' || k == 'O' || k == 'X')
                big = 1;
            uint32_t screen = func_800B6A98();
            int texels = func_80010378(icon);
            float w = func_800101D0(icon, (size * (float)screen) / (float)texels);
            if (big)
                w = w + w;
            width = width + w;
        } else if (c == 7) {
            i++;
        } else {
            uint32_t idx = B(font + 0x800 + c);
            int adv;
            if (idx != 0xFF) {
                uint8_t *g = font + idx * 0x10;
                adv = (H(g + 0xA) - H(g + 6)) + SH(font + 0x904);
            } else {
                adv = H(font + 0x902);
            }
            width = fmadds(scale * (float)adv, F(font + 0x908), width);
        }
        i++;
        c = str[i];
    } while (c != 0);
    return width;
}
