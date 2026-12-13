// Front-end options screen init (0x8001DC60): formats the four value strings from the front end's profile name
// (+0x468), runs the screen's base setup (vtable +0x1C slot +0x30), builds the title, hint and caption widgets and the
// four sound / music rows (0x5F6C.. ), then per row i (0..3, y = i * 0x800F2288 + 0x800F228C) the slider, its label,
// the value panel (+0x8AC, 0x8F0 each), arrows, value texts, the bar (+0x377C, 0x2BC each) and the preview
// (+0x426C, 0x740 each); finally registers all 51 widgets with the screen (vtable slot +0x38) and starts it.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))
#define KF(a) F(0x80170000u + (a))
#define FONT_BIG 0x80173D84u
#define FONT_SMALL 0x80173D74u

extern "C" {
void func_80010700(uint32_t dst, uint32_t name, uint32_t fmt);
void func_80010E5C(uint32_t w);
void func_8001083C(uint32_t w, int id);
void func_80010E74(uint32_t w, float scale);
void func_8001084C(uint32_t w, int align);
void func_80010660(uint32_t w, uint32_t font);
void func_80010854(uint32_t w, int a);
void func_8001034C(uint32_t w, float x, float y);
void func_80012B50(uint32_t panel, int a);
void func_80012434(uint32_t panel);
void func_800127E8(uint32_t panel, float x, float y);
void func_80012AD0(uint32_t panel, int on);
void func_80011644(uint32_t bar);
void func_80011E6C(uint32_t preview, int row);
void func_80014460(void *self);
void func_8001F108(void *self);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

static inline void text(uint32_t w, float scale, int align, uint32_t font) {
    func_80010E74(w, scale);
    func_8001084C(w, align);
    func_80010660(w, font);
}

static const uint16_t kWidgets[] = {
    0x1CC, 0x26C, 0x30C, 0x3AC, 0x20, 0x8AC, 0x2E9C, 0x330C, 0x377C, 0x426C, 0x119C, 0x2F2C, 0x339C,
    0x3A38, 0x49AC, 0x1A8C, 0x2FBC, 0x342C, 0x3CF4, 0x50EC, 0x237C, 0x304C, 0x34BC, 0x3FB0, 0x582C, 0xB0,
    0x13C, 0x44C, 0x4D8, 0x564, 0x5F0, 0x2C6C, 0x2CF8, 0x2D84, 0x2E10, 0x30DC, 0x3168, 0x31F4, 0x3280,
    0x354C, 0x35D8, 0x3664, 0x36F0, 0x5F6C, 0x5FF8, 0x6084, 0x6110, 0x619C, 0x623C, 0x62DC, 0x637C};

void func_8001DC60(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    W(s + 0x18) = 1;
    func_80010700(s + 0x619C, W(MGR + 0x518) + 0x468, 0x800F2234u);
    func_80010700(s + 0x623C, W(MGR + 0x518) + 0x468, 0x800F223Cu);
    func_80010700(s + 0x62DC, W(MGR + 0x518) + 0x468, 0x800F2244u);
    func_80010700(s + 0x637C, W(MGR + 0x518) + 0x468, 0x800F224Cu);
    uint32_t vt = W(s + 0x1C);
    ((void (*)(uint32_t))W(vt + 0x34))(s + H(vt + 0x30));

    uint32_t w = s + 0x20;
    func_80010E5C(w);
    func_8001083C(w, 0x24);
    float top = K(0x2258);
    F(s + 0x5C) = K(0x2254);
    F(s + 0x60) = top;
    text(w, K(0x225C), 3, FONT_BIG);
    func_80010854(w, 0);

    w = s + 0xB0;
    func_80010E5C(w);
    float left = K(0x2260);
    F(s + 0xEC) = left;
    F(s + 0xF0) = K(0x2264);
    text(w, KF(0x3D4C), 1, FONT_SMALL);
    W(s + 0xF4) = 1;
    W(s + 0x104) = 0;

    w = s + 0x13C;
    func_80010E5C(w);
    func_8001083C(w, 0xB0);
    F(s + 0x17C) = top;
    F(s + 0x178) = K(0x2268);
    text(w, K(0x225C), 1, FONT_BIG);
    func_80010854(w, 0);

    func_8001083C(s + 0x44C, 0x12);
    func_8001083C(s + 0x4D8, 0x13);
    func_8001083C(s + 0x564, 0xB1);
    func_8001083C(s + 0x5F0, 0xB2);

    float row_y = K(0x226C);
    static const struct { uint16_t off, id; uint16_t xk; } rows[3] = {{0x5F6C, 0xC3, 0x3D40}, {0x5FF8, 0xC4, 0x3D44},
                                                                       {0x6084, 0xC5, 0x3D48}};
    for (int k = 0; k < 3; k++) {
        w = s + rows[k].off;
        func_80010E5C(w);
        func_8001083C(w, rows[k].id);
        F(w + 0x40) = row_y;
        F(w + 0x3C) = KF(rows[k].xk);
        text(w, KF(0x3D54), 1, FONT_SMALL);
        W(w + 0x54) = 0;
        W(w + 0x44) = 1;
    }
    w = s + 0x6110;
    func_80010E5C(w);
    func_8001083C(w, 0xC2);
    F(s + 0x614C) = left;
    F(s + 0x6150) = K(0x2270);
    text(w, K(0x2274), 1, FONT_SMALL);
    W(s + 0x6154) = 1;
    W(s + 0x6164) = 1;

    for (int i = 0; i <= 3; i++) {
        uint8_t row = i;
        func_8001034C(s + 0x6210 + i * 0xA0, K(0x2278), K(0x227C));
        float y = fmadds((float)i, K(0x2288), K(0x228C));
        uint32_t a0 = i * 0xA0, a8 = i * 0x8C, a9 = i * 0x90, ap = i * 0x8F0, ab = i * 0x2BC, av = i * 0x740;
        W(s + 0x61E0 + a0) = 1;
        F(s + 0x208 + a0) = y;
        F(s + 0x20C + a0) = K(0x2290);
        W(s + 0x210 + a0) = 1;

        w = s + 0x44C + a8;
        func_80010E5C(w);
        F(s + 0x488 + a8) = y;
        F(s + 0x48C + a8) = K(0x2294);
        text(w, KF(0x3D50), 1, FONT_SMALL);
        W(s + 0x4A0 + a8) = 0;
        W(s + 0x490 + a8) = 1;

        uint32_t panel = s + 0x8AC + ap;
        func_80012B50(panel, 1);
        func_80012434(panel);
        F(s + 0x8E8 + ap) = y;
        F(s + 0x8EC + ap) = K(0x2298);
        func_800127E8(panel, K(0x2260), K(0x2260));
        W(s + 0x8F0 + ap) = 1;
        func_80012AD0(panel, 0);

        w = s + 0x2C6C + a8;
        func_8001083C(w, 0xB3);
        F(s + 0x2CA8 + a8) = y;
        F(s + 0x2CAC + a8) = K(0x229C);
        text(w, K(0x22A0), 1, FONT_SMALL);
        W(s + 0x2CC0 + a8) = 0;
        W(s + 0x2CB0 + a8) = 1;

        w = s + 0x2E9C + a9;
        func_80010E5C(w);
        func_8001083C(w, 0x24);
        F(s + 0x2ED8 + a9) = y;
        F(s + 0x2EDC + a9) = K(0x22A4);
        text(w, K(0x22A8), 1, FONT_BIG);
        func_80010854(w, 0);

        w = s + 0x30DC + a8;
        func_8001083C(w, 0x77);
        F(s + 0x3118 + a8) = y;
        F(s + 0x311C + a8) = K(0x22AC);
        text(w, K(0x22A0), 1, FONT_SMALL);
        W(s + 0x3130 + a8) = 0;
        W(s + 0x3120 + a8) = 1;

        w = s + 0x330C + a9;
        func_80010E5C(w);
        func_8001083C(w, 0x24);
        F(s + 0x3348 + a9) = y;
        F(s + 0x334C + a9) = K(0x22B0);
        text(w, K(0x22B4), 1, FONT_BIG);
        func_80010854(w, 0);

        w = s + 0x354C + a8;
        func_8001083C(w, 0x42);
        F(s + 0x3588 + a8) = y;
        F(s + 0x358C + a8) = K(0x22B8);
        text(w, K(0x22A0), 1, FONT_SMALL);
        W(s + 0x35A0 + a8) = 0;
        W(s + 0x3590 + a8) = 1;

        uint32_t bar = s + 0x377C + ab;
        B(bar + 0x2B4) = row;
        F(s + 0x37B8 + ab) = y - K(0x22BC);
        F(s + 0x37BC + ab) = K(0x22C0);
        func_80011644(bar);
        W(s + 0x37C0 + ab) = 1;
        func_80011E6C(s + 0x426C + av, row);
        F(s + 0x42A8 + av) = y;
        F(s + 0x42AC + av) = K(0x22C4);
    }

    for (unsigned k = 0; k < sizeof(kWidgets) / sizeof(kWidgets[0]); k++) {
        vt = W(s + 0x1C);
        ((void (*)(uint32_t, uint32_t))W(vt + 0x3C))(s + H(vt + 0x38), s + kWidgets[k]);
    }
    func_80014460(self);
    func_8001F108(self);
}
}
