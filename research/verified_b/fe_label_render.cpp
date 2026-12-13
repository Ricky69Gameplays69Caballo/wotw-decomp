// FE_CLabel::Render (0x8001085C, Render__9FE_CLabel). Builds the label text (text id +0x88, plus a second text
// id +0x8A unless it is 0x24) and draws it with TJ_RenderFormattedString. A highlighted label (+0x4C) also draws a
// backing bitmap (a temporary FE_CBitmap on the stack, shader chosen by W(0x801A5BFC)) sized to the text and
// scaled by a shared pulse: the scale F(0x801736D4) runs between 1 and -1 driven by the step counter
// B(0x801736D8), which only advances while W(0x801736D0) is set. Labels with +0x84 grow / shrink their size factor
// +0x78 between 1 and 1.15 when (un)highlighted; labels with +0x54 pulse their alpha (B(0x801736D9) stepping by
// B(0x801736DA) between 0x20 and 0x7F).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

struct PSR_FORMATTED_TEXT_DATA;

extern "C" {
void func_80010684(void *bitmap);                                       // FE_CBitmap::FE_CBitmap
const char *func_8000FFD4(int id);                                      // localised text
char *func_80082AD4(char *dst, const char *src);                        // strcpy
char *func_8008299C(char *dst, const char *src);                        // strcat
void func_80010700(void *bitmap, uint32_t gds, const char *shader);
int func_800103A0(void *sprite);                                        // sprite width in texels
int func_80010378(void *sprite);                                        // sprite height in texels
float func_8000BC6C(uint32_t font, const char *str, float size);       // string width
float func_8000BE78(uint32_t font, const char *str, float size);       // widest line
uint32_t func_800B6A90(void);                                           // screen width
uint32_t func_800B6A98(void);                                           // screen height
void func_8001034C(void *sprite, float sx, float sy);                   // sprite scale
void func_80010740(void *bitmap);                                       // FE_CBitmap::Render
void func_8000AF94(uint32_t fonts, uint32_t *color);
void func_8000AF84(uint32_t fonts, int flags);
void func_8000AF8C(uint32_t fonts, float size);
void func_8000AF7C(uint32_t fonts, uint32_t *color);
void func_8000AF6C(uint32_t fonts, int flags);
void func_8000AF74(uint32_t fonts, float size);
void func_8000B91C(PSR_FORMATTED_TEXT_DATA *d, float x, float y, const char *fmt, ...);   // TJ_RenderFormattedString
void func_800106D0(void *bitmap, int flags);                            // FE_CBitmap::~FE_CBitmap
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

#define PULSE_ON W(0x801736D0u)
#define PULSE F(0x801736D4u)
#define PULSE_STEP B(0x801736D8u)
#define ALPHA B(0x801736D9u)
#define ALPHA_STEP B(0x801736DAu)

extern "C" void Render__9FE_CLabel(uint8_t *self) {
    struct {                    // mirrors sp+8 .. sp+0x1C8 of the original
        uint32_t color[4];
        char text[0x100];
        uint8_t bitmap[0xA0];   // FE_CBitmap; its sprite is at +0x74
        uint32_t tint[4];
    } f;
    uint8_t *bm = f.bitmap;
    uint8_t *sprite = bm + 0x74;
    for (int k = 0; k < 4; k++)
        f.color[k] = W(0x800F1310u + k * 4);
    func_80010684(bm);
    if (W(self + 0x44) != 0) {
        func_80082AD4(f.text, func_8000FFD4(H(self + 0x88)));
        if (B(self + 0x8A) != 0x24)
            func_8008299C(f.text, func_8000FFD4(B(self + 0x8A)));
        float size;
        if (W(self + 0x4C) != 0) {
            if (W(self + 0x84) != 0) {
                float grow = F(self + 0x78) + F(0x800F1330u);
                float top = F(0x800F1334u);
                F(self + 0x78) = grow;
                if (grow > top)
                    F(self + 0x78) = top;
                size = F(self + 0x74) * F(self + 0x78);
            } else {
                size = F(self + 0x74);
            }
            if (W(0x801A5BFCu) != 0)
                func_80010700(bm, W(MGR + 0x518) + 0x468, (const char *)0x800F1320u);
            else
                func_80010700(bm, W(MGR + 0x518) + 0x468, (const char *)0x800F1328u);
            int lines = 1;
            int texw = func_800103A0(sprite);
            int texh = func_80010378(sprite);
            const char *p = f.text;
            if (f.text[0] != 0) {
                do {
                    char ch = *p++;
                    if (ch == '\n')
                        lines++;
                } while (*p != 0);
            }
            float w;
            if (lines == 1)
                w = func_8000BC6C(W(W(self + 0x80)), f.text, F(self + 0x74));
            else
                w = func_8000BE78(W(W(self + 0x80)), f.text, F(self + 0x74));
            uint32_t sw = func_800B6A90();
            float t = (w * (float)sw) / (float)texw;
            float sx = t + t;
            uint32_t sh = func_800B6A98();
            float u = (size * (float)sh) / (float)texh;
            float sy = u + u;
            float widest = F(0x800F1348u);
            if (sx > widest)
                sx = widest;
            float scale = F(0x800F134Cu);
            if (PULSE == scale) {
                if (PULSE_ON != 0)
                    PULSE_STEP = PULSE_STEP + 1;
                uint32_t n = PULSE_STEP;
                scale = ((float)(int)n * F(0x800F1350u)) / F(0x800F1354u) + scale;
                if (n == 0xF) {
                    PULSE_STEP = 0x19;
                    PULSE = F(0x800F1358u);
                }
            } else {
                if (PULSE_ON != 0)
                    PULSE_STEP = PULSE_STEP - 1;
                uint32_t n = PULSE_STEP;
                float one = scale;
                scale = ((float)(int)n * F(0x800F1350u)) / F(0x800F135Cu) + scale;
                if (n == 0) {
                    PULSE = one;
                    PULSE_STEP = n;
                }
            }
            sy = sy * scale;
            sx = sx * scale;
            if (lines > 1) {
                float k = F(0x800F1360u);
                sy = sy * ((float)lines * k);
                sx = sx * k;
            }
            F(bm + 0x3C) = F(self + 0x3C);
            if (H(self + 0x7C) & 2)
                F(bm + 0x40) = F(self + 0x40);
            else
                F(bm + 0x40) = fmadds(size, F(0x800F1364u), F(self + 0x40));
            W(bm + 0x44) = 1;
            func_8001034C(sprite, sx, sy);
            func_80010740(bm);
        } else {
            if (W(self + 0x84) != 0) {
                float shrink = F(self + 0x78) - F(0x800F1330u);
                float bottom = F(0x800F134Cu);
                F(self + 0x78) = shrink;
                if (shrink < bottom)
                    F(self + 0x78) = bottom;
                size = F(self + 0x74) * F(self + 0x78);
            } else {
                size = F(self + 0x74);
            }
        }
        if (W(self + 0x50) != 0) {
            for (int k = 0; k < 4; k++)
                f.tint[k] = f.color[k];
        } else {
            for (int k = 0; k < 4; k++)
                f.tint[k] = W(self + 0x58 + k * 4);
        }
        if (W(self + 0x54) != 0) {
            int a = ALPHA + ALPHA_STEP;
            ALPHA = a;
            if (a & 0x80) {
                ALPHA_STEP = 0xFE;
                ALPHA = 0x7F;
            }
            if (ALPHA <= 0x1F) {
                ALPHA_STEP = 2;
                ALPHA = 0x20;
            }
            f.tint[3] = ALPHA;
        }
        uint32_t fonts = W(MGR + 0x514);
        if (W(self + 0x80) == fonts + 0x2568) {
            func_8000AF94(fonts, f.tint);
            func_8000AF84(W(MGR + 0x514), H(self + 0x7C));
            func_8000AF8C(W(MGR + 0x514), size);
        } else {
            func_8000AF7C(fonts, f.tint);
            func_8000AF6C(W(MGR + 0x514), H(self + 0x7C));
            func_8000AF74(W(MGR + 0x514), size);
        }
        func_8000B91C((PSR_FORMATTED_TEXT_DATA *)W(self + 0x80), F(self + 0x3C), F(self + 0x40), f.text);
    }
    func_800106D0(bm, 2);
}
