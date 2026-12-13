// Formatted string renderer (0x8000AFB4, func_8000AFB4): draws str with font at (x, y), glyphs scaled to size.
// Each printable character is drawn from the font and again, centred over it, from the companion font (the small
// font of the same fonts object); the pen advances by the wider of the two plus the font spacing. Control codes:
// 0x0B draws the next character at half size, 0x07 '0' / '1' sets the colour to the caller's colour or to the
// highlight colour, 0x08 x/o/t/s/i/d draws a controller button icon (upper case: at double size), 0x09 is a tab and
// 0x0A a new line. Characters without a glyph advance by the font's blank width.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_800B42EC(uint8_t *glyph, uint32_t *color, float x0, float y0, float x1, float y1);   // draw glyph quad
uint32_t func_800B6A98(void);                        // screen height
int func_80010378(uint8_t *icon);                    // icon height in texels
void func_8001034C(uint8_t *icon, float sx, float sy);   // icon scale
float func_800101C0(uint8_t *icon);                  // icon half width
float func_800101C8(uint8_t *icon);                  // icon half height
void func_80010108(uint8_t *icon);                   // draw icon
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline float span(uint8_t *g, int hi, int lo) {
    return (float)(int)(H(g + hi) - H(g + lo));
}

extern "C" void func_8000AFB4(uint8_t *font, const uint8_t *str, uint32_t *color, float x, float y, float size) {
    float w = F(0x800F0D0Cu);
    float px = w, w2 = w, h2 = w, py = w;
    int i = 0;
    uint32_t fonts = W(MGR + 0x514);
    uint8_t *icons, *small;
    if ((uint32_t)font == fonts + 0x92C) {
        icons = (uint8_t *)(fonts + 0x1B54);
        small = (uint8_t *)(fonts + 0x1248);
    } else {
        icons = (uint8_t *)(fonts + 0x2E84);
        small = (uint8_t *)(fonts + 0x2578);
    }
    struct {
        uint32_t col[4];
        uint32_t icon_col[4];
    } l;
    for (int k = 0; k < 4; k++)
        l.col[k] = W(0x800F0CFCu + k * 4);
    if (color != 0)
        for (int k = 0; k < 4; k++)
            l.col[k] = color[k];
    float scale = size / (float)(int)H(font + 0x900);
    uint32_t c = str[0];
    if (c == 0)
        return;
    float half = F(0x800F0D18u);
    do {
        int halved = 0;
        if (c == 0xB) {
            halved = 1;
            i++;
        }
        uint32_t ch = str[i];
        uint32_t idx = B(font + 0x800 + ch);
        if (idx != 0xFF) {
            uint8_t *g = font + idx * 0x10;
            w = span(g, 0xA, 6) * scale * F(font + 0x908);
            float h = span(g, 0xC, 8) * scale;
            if (halved) {
                w = w * half;
                h = h * half;
            }
            float y0 = y + py;
            float x0 = x + px;
            func_800B42EC(g, l.col, x0, y0, x + w + px, y0 + h);
            uint32_t idx2 = B(small + 0x800 + str[i]);
            if (idx2 != 0xFF) {
                uint8_t *g2 = small + idx2 * 0x10;
                float t = w * half;
                float sx = x + t;
                float cx = x0 + t;
                w2 = span(g2, 0xA, 6) * scale * F(small + 0x908);
                float hw = w2 * half;
                h2 = span(g2, 0xC, 8) * scale;
                float hh = h2 * half;
                float b = y + hh;
                float r = sx + hw;
                float tp = y - hh;
                float lf = cx - hw;
                func_800B42EC(g2, l.col, lf, tp + py, r + px, b + py);
            }
            if (w > w2)
                px = px + fmadds((float)(int)SH(font + 0x904) * scale, F(font + 0x908), w);
            else
                px = px + fmadds((float)(int)SH(small + 0x904) * scale, F(small + 0x908), w2);
        } else {
            switch (ch) {
            case 7:
                i++;
                if (str[i] == '0') {
                    for (int k = 0; k < 4; k++)
                        l.col[k] = color[k];
                } else if (str[i] == '1') {
                    l.col[0] = 0xC7;
                    l.col[1] = 0x64;
                    l.col[2] = 0;
                    l.col[3] = 0x7F;
                }
                break;
            case 0xA:
                py = py + (size + h2);
                px = F(0x800F0D0Cu);
                break;
            case 9:
                px = fmadds(w, F(0x800F0D1Cu), px);
                break;
            case 8: {
                int big = 0;
                i++;
                l.icon_col[2] = 0x80;
                l.icon_col[1] = 0x80;
                l.icon_col[0] = 0x80;
                l.icon_col[3] = color != 0 ? color[3] : 0x80;
                uint8_t *p, *q;
                switch (str[i]) {
                case 'X': big = 1; /* fall through */
                case 'x': p = q = icons + 0x58; break;
                case 'O': big = 1; /* fall through */
                case 'o': p = q = icons + 0x2C; break;
                case 'T': big = 1; /* fall through */
                case 't': p = q = icons; break;
                case 'S': big = 1; /* fall through */
                case 's': p = q = icons + 0x84; break;
                case 'I': big = 1; /* fall through */
                case 'i': p = icons + 0xB0; q = icons + 0x84; break;   // measured with the S icon, as in the original
                case 'D': big = 1; /* fall through */
                case 'd': p = q = icons + 0xDC; break;
                default: p = 0; q = 0; break;
                }
                if (p != 0) {
                    uint32_t screen = func_800B6A98();
                    int texels = func_80010378(q);
                    float s = (size * (float)screen) / (float)texels;
                    func_8001034C(p, s, s);
                    F(p + 0x20) = x + px + func_800101C0(q);
                    float oy = func_800101C8(q);
                    W(p + 0x28) = (uint32_t)l.icon_col;
                    F(p + 0x24) = y + py + oy;
                    if (big)
                        func_8001034C(p, s + s, s + s);
                    func_80010108(p);
                }
                float hw = func_800101C0(icons + 0x58);
                px = px + fmadds((float)(int)SH(font + 0x904) * scale, F(font + 0x908), hw + hw);
                break;
            }
            default:
                px = fmadds(scale * (float)(int)H(font + 0x902), F(font + 0x908), px);
                break;
            }
        }
        i++;
        c = str[i];
    } while (c != 0);
}
