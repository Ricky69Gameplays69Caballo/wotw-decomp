// Widest line of a multi-line string (0x8000BE78, func_8000BE78). Copies the string, splits it at the delimiters
// of 0x800F0D28 and measures each line like func_8000BC6C (fonts_string_width.cpp), returning the maximum. Two
// differences from that helper are kept: characters are sign-extended before the glyph-map lookup, and the icon
// code 0x08 takes its double-size flag from the first character of the whole input string, not from the letter
// after the code (which is skipped).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
char *func_80082AD4(char *dst, const char *src);                           // strcpy
char *func_80082D10(char *s, const char *delim);                           // strtok
uint32_t func_800B6A98(void);                                              // screen height
int func_80010378(uint8_t *icon);                                          // icon height in texels
float func_800101D0(uint8_t *icon, float scale);                          // icon width at a scale
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" float func_8000BE78(uint8_t *font, const uint8_t *str, float size) {
    char buf[0x80];
    func_80082AD4(buf, (const char *)str);
    uint32_t fonts = W(MGR + 0x514);
    uint8_t *icons = (uint8_t *)(fonts + 0x2E84);
    if ((uint32_t)font == fonts + 0x92C)
        icons = (uint8_t *)(fonts + 0x1B54);
    float widest = F(0x800F0D58u);
    float scale = size / (float)(int)H(font + 0x900);
    char *tok = func_80082D10(buf, (const char *)0x800F0D28u);
    while (tok != 0) {
        const char *p = tok;
        float width = F(0x800F0D58u);
        if (*p != 0) {
            uint8_t *icon = icons + 0x58;
            do {
                int c = (int8_t)*p;
                if (c == 8) {
                    uint32_t k = str[0];
                    p++;
                    int big = 0;
                    if (k == 'S' || k == 'T' || k == 'D' || k == 'O' || k == 'X')
                        big = 1;
                    uint32_t screen = func_800B6A98();
                    int texels = func_80010378(icon);
                    float w = func_800101D0(icon, (size * (float)screen) / (float)texels);
                    if (big)
                        w = w + w;
                    width = width + w;
                } else if (c == 7) {
                    p++;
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
            } while (*++p != 0);
        }
        if (width > widest)
            widest = width;
        tok = func_80082D10(0, (const char *)0x800F0D28u);
    }
    return widest;
}
