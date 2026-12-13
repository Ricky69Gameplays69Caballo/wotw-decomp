// Formatted multi-line text (0x8000B91C, TJ_RenderFormattedString); line widths come from 0x8000BC6C (fonts_string_width.cpp).
// The text data is { font, size, colour, flags }: flags 1 centres each line horizontally on x, 4 right-aligns it,
// 2 centres the block of lines vertically on y (otherwise lines go down from y, 1.2 * size apart).
#include <stdarg.h>
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

struct PSR_FORMATTED_TEXT_DATA {
    uint8_t *font;
    float size;
    uint32_t *color;
    uint16_t flags;
};

extern "C" {
int func_800826D0(char *buf, const char *fmt, va_list ap);                  // vsprintf
char *func_80082D10(char *s, const char *delim);                           // strtok
void func_8000AFB4(uint8_t *font, const char *str, uint32_t *color, float x, float y, float size);
float func_8000BC6C(uint8_t *font, const uint8_t *str, float size);
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" void TJ_RenderFormattedString__FP24_PSR_FORMATTED_TEXT_DATAffPce(PSR_FORMATTED_TEXT_DATA *d, float x, float y,
                                                                          const char *fmt, ...) {
    char buf[0x100];
    va_list ap;
    va_start(ap, fmt);
    float down = F(0x800F0D2Cu);
    func_800826D0(buf, fmt, ap);
    int lines = 1;
    const char *p = buf;
    if (buf[0] != 0) {
        do {
            char ch = *p++;
            if (ch == '\n') {
                if (*p == 0)
                    break;
                lines++;
            }
        } while (*p != 0);
    }
    int mid = lines / 2;
    int even = (lines & 1) == 0;
    float gap = d->size * F(0x800F0D30u);
    int line = 0;
    char *tok = func_80082D10(buf, (const char *)0x800F0D28u);
    if (tok == 0)
        return;
    float half = F(0x800F0D34u);
    float spacing = F(0x800F0D40u);
    do {
        float ty = y;
        float tx = x;
        if (*(volatile uint16_t *)&d->flags & 2) {
            if (even) {
                float hg = gap * half;
                if (line < mid) {
                    float above = (float)(mid - (line + 1)) * gap;
                    float off = fmadds((float)(mid - line), *(volatile float *)&d->size, above);
                    ty = ty - (off + hg);
                } else {
                    float step = *(volatile float *)&d->size + gap;
                    ty = ty + fmadds((float)(line - mid), step, hg);
                }
            } else {
                float sz = *(volatile float *)&d->size;
                float hs = sz * half;
                if (line <= mid) {
                    ty = ty - fmadds((float)(mid - line), sz + gap, hs);
                } else {
                    ty = ty + fmadds((float)(line - mid - 1), sz + gap, hs + gap);
                }
            }
            line++;
        }
        if (*(volatile uint16_t *)&d->flags & 1)
            tx = x - func_8000BC6C(d->font, (const uint8_t *)tok, *(volatile float *)&d->size) * half;
        if (*(volatile uint16_t *)&d->flags & 4)
            tx = tx - func_8000BC6C(d->font, (const uint8_t *)tok, *(volatile float *)&d->size);
        func_8000AFB4(d->font, tok, d->color, tx, ty + down, *(volatile float *)&d->size);
        tok = func_80082D10(0, (const char *)0x800F0D28u);
        if (!(*(volatile uint16_t *)&d->flags & 2)) {
            float sz = *(volatile float *)&d->size;
            down = down + fmadds(sz, spacing, sz);
        }
    } while (tok != 0);
    va_end(ap);
}
