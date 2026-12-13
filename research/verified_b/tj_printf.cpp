// TJ text printf (0x800B48DC). Formats the arguments (vsprintf 0x800826D0) and draws the result with the text
// object's font (+0), size (+4) and colour (+8), aligned by its flags (+0xC): bit 2 centres vertically on the line
// height, bit 1 centres and bit 4 right-aligns horizontally on the string width (TJ_StringWidth 0x800B4800).
#include <stdint.h>
#include <stdarg.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))

extern "C" {
int func_800826D0(char *buf, const char *fmt, va_list ap);      // vsprintf
float func_800B4800(uint32_t font, const char *str, float size);   // TJ_StringWidth
void func_800B4664(uint32_t font, const char *str, float x, float y, float size, uint32_t colour);   // TJ_RenderString

void func_800B48DC(uint8_t *text, float x, float y, const char *fmt, ...) {
    char buf[0x100];
    va_list ap;
    va_start(ap, fmt);
    func_800826D0(buf, fmt, ap);
    va_end(ap);
    uint16_t flags = H(text + 0xC);
    if (flags & 2) {
        float lh = (float)(int)H(W(text) + 0x900);
        float s = F(text + 4) / lh;
        float t = lh * s;
        t = t * F(0x800F7DB0u);
        y = y - t;
    }
    if (flags & 1) {
        float w = func_800B4800(W(text), buf, F(text + 4));
        w = w * F(0x800F7DB0u);
        x = x - w;
    }
    if (H(text + 0xC) & 4) {
        float w = func_800B4800(W(text), buf, F(text + 4));
        x = x - w;
    }
    func_800B4664(W(text), buf, x, y, F(text + 4), W(text + 8));
}
}
