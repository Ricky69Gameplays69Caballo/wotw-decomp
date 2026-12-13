// TJ_RenderString(_PSR_FONT_DEFINITION *, unsigned char *, float) (0x800B4664). Draws a string with a sprite font:
// characters map through the glyph table (+0x800, 0xFF = no glyph) to 0x10-byte glyph sprites; each glyph is drawn
// (0x800B42EC) from the pen position over its texel size times scale (size / the font's line height +0x900),
// widened by the aspect factor (+0x908), and the pen advances by that width plus the letter spacing (+0x904);
// a character without a glyph advances by the space width (+0x902).
#include <stdint.h>

#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" void func_800B42EC(uint8_t *glyph, uint32_t *colour, int unused, int arg, float x0, float y0, float x1, float y1);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void func_800B4664(uint8_t *font, const uint8_t *str, float x, float y, float size, uint32_t *colour,
                              int unused, int arg) {
    float scale = size / (float)(int)H(font + 0x900);
    for (int i = 0; str[i] != 0; i++) {
        uint8_t g = B(font + 0x800 + str[i]);
        if (g == 0xFF) {
            float adv = scale * (float)(int)H(font + 0x902);
            x = fmadds(adv, F(font + 0x908), x);
            continue;
        }
        uint8_t *glyph = font + g * 0x10;
        float w = (float)(int)(H(glyph + 0xA) - H(glyph + 6));
        float h = (float)(int)(H(glyph + 0xC) - H(glyph + 8));
        float aspect = F(font + 0x908);
        float wd = w * scale;
        wd = wd * aspect;
        func_800B42EC(glyph, colour, 0, arg, x, y, x + wd, fmadds(h, scale, y));
        float sp = (float)(int)(int16_t)H(font + 0x904) * scale;
        x = x + fmadds(sp, F(font + 0x908), wd);
    }
}
