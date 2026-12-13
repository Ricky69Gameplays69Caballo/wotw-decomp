// Front-end tag-team select update (0x80025538). Both pages g (0 / 1) run every frame; each page has a current
// player byte (+0x46C8 + g), a locked word (+0x46CC + g * 4), its panels (+0x20 + g * 0x11E0 + p * 0x8F0) and the
// states of its two slots (+0x23E0 + g * 8 + p * 4). Unlocked pages animate their panels. State 5 marks a team
// that is waiting for the other one: its pad (the other page's) can confirm or cancel the whole selection, and
// with fewer than two pads connected the missing team is reset. Per slot state: 0 waiting, 1 choosing (scroll,
// confirm the pair -> 3), 3 handicap (-> 4 or back to 1), 4 confirmed (wait for the other team -> 5, or cancel),
// 5 waiting team (cancel back to 3). Ends with 0x10 when both teams are confirmed and a start button is pressed,
// 4 when the first slot leaves, else 5.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F0000u + (off))

extern "C" {
void func_8001598C(uint32_t fe, int a);
void func_80014408(void *self);
int func_80015994(uint32_t fe);
void func_800104EC(uint32_t panel);
void func_800127E8(uint32_t panel, float x, float y);
void func_8001034C(uint32_t w, float x, float y);
void func_80011284(uint32_t w, float x, float y);
int func_8000650C(uint32_t pads, int button, int pad);
void func_8007AAAC(uint32_t snd, int id);
void func_80011730(uint32_t w, int mode);
void func_80012988(uint32_t panel, int page, int player, int follow);
void func_8001288C(uint32_t panel, int page, int player, int follow);
int func_80012AC8(uint32_t panel);
void func_80010418(uint32_t panel);
void func_80012AD0(uint32_t panel, int on);
void func_8001044C(uint32_t panel, float t, uint32_t a, uint32_t b, uint32_t c, uint32_t d);
int func_800066C8(uint32_t pads, int pad);
void func_8001083C(uint32_t w, int id);

static inline void snd(int id) {
    func_8007AAAC(W(MGR + 0x2D894), id);
}

static inline void layout(uint32_t panel, uint32_t a, uint32_t b, uint32_t c, uint32_t d) {
    func_8001044C(panel, K(0x2500), a, b, c, d);
}

static inline void reload_panels(uint32_t s, uint32_t g) {
    for (uint8_t k = 0; k != 2; k++) {
        uint32_t o = k * 0x8F0 + g * 0x11E0;
        func_80010418(s + 0x20 + o);
        F(s + 0x5C + o) = F(s + 0x4C + o);
        F(s + 0x60 + o) = F(s + 0x50 + o);
        func_800127E8(s + 0x20 + o, F(s + 0x54 + o), F(s + 0x58 + o));
    }
}

int func_80025538(uint8_t *self) {
    uint32_t s = (uint32_t)self;
    uint32_t pads = W(MGR + 0x4FC);
    func_8001598C(W(MGR + 0x518), 1);
    func_80014408(self);
    if (func_80015994(W(MGR + 0x518)) == 0) {
        uint32_t st = s + 0x23E0;
        for (uint8_t g = 0; g != 2; g++) {
            uint32_t locked = s + 0x46CC + g * 4, slots = st + g * 8;
            if (W(locked) == 0) {
                float zero = K(0x24FC);
                for (uint8_t k = 0; k != 2; k++) {
                    uint32_t o = k * 0x8F0 + g * 0x11E0, panel = s + 0x20 + o;
                    func_800104EC(panel);
                    F(s + 0x5C + o) = F(s + 0x4C + o);
                    F(s + 0x60 + o) = F(s + 0x50 + o);
                    func_800127E8(panel, F(s + 0x54 + o), F(s + 0x58 + o));
                    uint32_t a = k * 0x5C4 + g * 0xB88, b = k * 0xA0 + g * 0x140;
                    F(s + 0x29A4 + a) = F(s + 0x5C + o);
                    F(s + 0x40B4 + b) = F(s + 0x5C + o);
                    F(s + 0x29A8 + a) = F(s + 0x60 + o);
                    F(s + 0x40B8 + b) = F(s + 0x60 + o);
                    float x = F(s + 0x54 + o);
                    if (x < zero)
                        x = -x;
                    float y = F(s + 0x58 + o);
                    func_8001034C(s + 0x4078 + g * 0x140 + k * 0xA0 + 0x74, x, y);
                    func_80011284(s + 0x2968 + g * 0xB88 + k * 0x5C4, x, y);
                }
            }
            int pad = g, toggle = 0, waiting = 0;
            uint32_t me = B(s + 0x46C8 + g), other = me == 0;
            if (W(st + me * 4) == 5) {
                waiting = 1;
                pad = 0;
                B(W(MGR + 0x518) + 0x577) = 1;
                B(W(MGR + 0x518) + 0x578) = 1;
            }
            if (W(st + 8 + me * 4) == 5) {
                pad = 1;
                waiting = 1;
                B(W(MGR + 0x518) + 0x560) = 1;
                B(W(MGR + 0x518) + 0x561) = 1;
            }
            if (waiting) {
                int team = pad == 0;
                if (func_8000650C(W(MGR + 0x4FC), 1, team) || func_8000650C(W(MGR + 0x4FC), 0, team)) {
                    snd(0x13);
                    B(W(MGR + 0x518) + 0x560 + team * 0x17) = 0;
                    B(W(MGR + 0x518) + 0x561 + team * 0x17) = 0;
                    W(s + 0x46CC + team * 4) = 0;
                    W(st + other * 4 + pad * 8) = 4;
                    W(st + me * 4 + pad * 8) = 4;
                    W(s + 0x40BC + me * 0xA0 + team * 0x140) = 0;
                    W(s + 0x29AC + me * 0x5C4 + team * 0xB88) = 0;
                    W(s + 0x64 + me * 0x8F0 + team * 0x11E0) = 1;
                    W(st + me * 4 + team * 8) = 0;
                    W(s + 0x40BC + other * 0xA0 + team * 0x140) = 1;
                    W(s + 0x29AC + other * 0x5C4 + team * 0xB88) = 1;
                    W(s + 0x64 + other * 0x8F0 + team * 0x11E0) = 0;
                    W(st + other * 4 + team * 8) = 0;
                    W(s + 0x2434 + team * 0x2BC) = 0;
                    if (team == 0)
                        func_8001083C(s + 0x4524, 0x71);
                    else
                        func_8001083C(s + 0x4524 + team * 0x8C, 0x72);
                    W(s + 0x4568 + team * 0x8C) = 1;
                    W(s + 0x4680) = 0;
                    pad = team;
                }
            } else {
                B(W(MGR + 0x518) + 0x560) = 0;
                B(W(MGR + 0x518) + 0x561) = 0;
                B(W(MGR + 0x518) + 0x577) = 0;
                B(W(MGR + 0x518) + 0x578) = 0;
                uint8_t n = func_800066C8(W(MGR + 0x4FC), 0) != 0;
                if (func_800066C8(W(MGR + 0x4FC), 1) != 0)
                    n = n + 1;
                if (n != 2) {
                    uint32_t q = func_800066C8(W(MGR + 0x4FC), 1) == 0;
                    for (uint8_t k = 0; k != 2; k++) {
                        func_80012AD0(s + q * 0x11E0 + 0x20 + k * 0x8F0, 0);
                        W(st + k * 4 + q * 8) = 0;
                        W(s + 0x64 + k * 0x8F0 + q * 0x11E0) = 0;
                        W(s + 0x40BC + k * 0xA0 + q * 0x140) = 1;
                        W(s + 0x29AC + k * 0x5C4 + q * 0xB88) = 1;
                    }
                    uint32_t vt = W(s + q * 0x2BC + 0x2460);
                    ((void (*)(uint32_t))W(vt + 0x24))(s + q * 0x2BC + 0x23F0 + H(vt + 0x20));
                    W(s + q * 0x2BC + 0x2434) = 0;
                    W(s + 0x18) = 1;
                    func_8001083C(s + q * 0x8C + 0x4524, 0x71);
                    W(s + 0x4568 + q * 0x8C) = 1;
                    W(s + 0x4680) = 0;
                    W(s + 0x46CC + q * 4) = 0;
                }
            }
            uint32_t mine = slots + me * 4, theirs = slots + other * 4;
            uint32_t base = s + g * 0x11E0 + 0x20;
            switch (W(mine)) {
            case 0:
                if (func_8000650C(pads, 1, pad) || func_8000650C(pads, 0, pad) || func_8000650C(pads, 3, pad) ||
                    func_8000650C(pads, 4, pad)) {
                    W(s + 0x40BC + me * 0xA0 + g * 0x140) = 0;
                    W(s + 0x29AC + me * 0x5C4 + g * 0xB88) = 0;
                    W(s + 0x64 + me * 0x8F0 + g * 0x11E0) = 1;
                    W(mine) = 1;
                    snd(4);
                }
                if (func_8000650C(pads, 5, pad) || func_8000650C(pads, 6, pad)) {
                    toggle = 1;
                    snd(5);
                }
                if (func_8000650C(pads, 2, pad)) {
                    snd(1);
                    if (W(st + other * 4) == 0 && W(st + 8 + other * 4) == 0)
                        return 4;
                    toggle = 1;
                }
                break;
            case 1:
                if (func_8000650C(pads, 2, pad)) {
                    snd(1);
                    if (W(theirs) == 0)
                        W(s + 0x4568 + g * 0x8C) = 1;
                    W(s + 0x40BC + me * 0xA0 + g * 0x140) = 1;
                    W(s + 0x29AC + me * 0x5C4 + g * 0xB88) = 1;
                    W(s + 0x64 + me * 0x8F0 + g * 0x11E0) = 0;
                    W(mine) = 0;
                    W(locked) = 0;
                }
                if (func_8000650C(pads, 3, pad)) {
                    func_80012988(base + me * 0x8F0, g, me, W(theirs) == 0);
                    if (W(theirs) == 0) {
                        int c = func_80012AC8(base + me * 0x8F0);
                        if (c == func_80012AC8(base + other * 0x8F0))
                            func_80012988(base + other * 0x8F0, g, other, 1);
                    }
                }
                if (func_8000650C(pads, 4, pad)) {
                    func_8001288C(base + me * 0x8F0, g, me, W(theirs) == 0);
                    if (W(theirs) == 0) {
                        int c = func_80012AC8(base + me * 0x8F0);
                        if (c == func_80012AC8(base + other * 0x8F0))
                            func_8001288C(base + other * 0x8F0, g, other, 1);
                    }
                }
                if (func_8000650C(pads, 5, pad) || func_8000650C(pads, 6, pad)) {
                    toggle = 1;
                    snd(5);
                }
                if (func_8000650C(pads, 1, pad)) {
                    if (W(theirs) == 0) {
                        toggle = 1;
                        snd(0x13);
                    } else {
                        snd(2);
                        W(s + 0x2434 + g * 0x2BC) = 1;
                        W(mine) = 3;
                        W(theirs) = 3;
                        W(locked) = 1;
                        reload_panels(s, g);
                        func_80012AD0(base + me * 0x8F0, 1);
                        func_80012AD0(base + other * 0x8F0, 1);
                    }
                }
                break;
            case 3:
                if (func_8000650C(pads, 3, pad)) {
                    uint32_t h = W(MGR + 0x518) + 0x564 + g * 0x17;
                    uint8_t v = B(h);
                    if (v != 0) {
                        B(h) = v - 1;
                        uint32_t h2 = W(MGR + 0x518) + 0x565 + g * 0x17;
                        B(h2) = B(h2) - 1;
                        snd(0);
                    }
                }
                if (func_8000650C(pads, 4, pad)) {
                    uint32_t h = W(MGR + 0x518) + 0x564 + g * 0x17;
                    uint8_t v = B(h);
                    if (v <= 4) {
                        B(h) = v + 1;
                        uint32_t h2 = W(MGR + 0x518) + 0x565 + g * 0x17;
                        B(h2) = B(h2) + 1;
                    }
                    snd(0);
                }
                if (func_8000650C(pads, 2, pad)) {
                    snd(1);
                    W(s + 0x2434 + g * 0x2BC) = 0;
                    W(locked) = 0;
                    W(mine) = 1;
                    W(theirs) = 1;
                }
                if (func_8000650C(pads, 1, pad)) {
                    snd(0x13);
                    if (pad != g)
                        func_80011730(s + g * 0x2BC + 0x23F0, 3);
                    else if (g == 0)
                        func_80011730(s + 0x23F0, 1);
                    else
                        func_80011730(s + g * 0x2BC + 0x23F0, 2);
                    W(mine) = 4;
                    W(theirs) = 4;
                }
                break;
            case 4: {
                W(s + 0x4568 + g * 0x8C) = 0;
                if (func_8000650C(pads, 2, pad)) {
                    if (pad != g) {
                        func_8001083C(s + 0x4524 + g * 0x8C, 0x79);
                        W(s + 0x4568 + g * 0x8C) = 1;
                    }
                    snd(1);
                    W(s + 0x2434 + g * 0x2BC) = 1;
                    func_80011730(s + g * 0x2BC + 0x23F0, 0);
                    W(mine) = 3;
                    W(theirs) = 3;
                }
                uint32_t og = g == 0;
                if (W(st + other * 4 + og * 8) == 0 && W(st + me * 4 + og * 8) == 0) {
                    W(mine) = 5;
                    W(theirs) = 5;
                    W(s + 0x4568 + og * 0x8C) = 1;
                    func_8001083C(s + 0x4524 + og * 0x8C, 0x79);
                }
                break;
            }
            case 5:
                if (func_8000650C(W(MGR + 0x4FC), 2, pad)) {
                    uint32_t og = pad == 0;
                    if (W(st + other * 4 + og * 8) == 0 && W(st + me * 4 + og * 8) == 0) {
                        snd(1);
                        W(s + 0x2434 + pad * 0x2BC) = 1;
                        func_80011730(s + pad * 0x2BC + 0x23F0, 0);
                        W(st + me * 4 + pad * 8) = 3;
                        W(st + other * 4 + pad * 8) = 3;
                        func_8001083C(s + og * 0x8C + 0x4524, 0x72);
                    }
                }
                break;
            }
            if (toggle && W(locked) == 0) {
                if (me == 0) {
                    B(s + 0x46C8 + g) = 1;
                    if (g == 0) {
                        layout(s + 0x20, 0x80173DF8u, 0x80173E00u, 0x80173E08u, 0x80173E10u);
                        layout(s + 0x910, 0x80173E08u, 0x80173E10u, 0x80173DF8u, 0x80173E00u);
                    } else {
                        layout(s + 0x1200, 0x80173E18u, 0x80173E20u, 0x80173E28u, 0x80173E30u);
                        layout(s + 0x1AF0, 0x80173E28u, 0x80173E30u, 0x80173E18u, 0x80173E20u);
                    }
                } else {
                    B(s + 0x46C8 + g) = 0;
                    if (g == 0) {
                        layout(s + 0x910, 0x80173DF8u, 0x80173E00u, 0x80173E08u, 0x80173E10u);
                        layout(s + 0x20, 0x80173E08u, 0x80173E10u, 0x80173DF8u, 0x80173E00u);
                    } else {
                        layout(s + 0x1AF0, 0x80173E18u, 0x80173E20u, 0x80173E28u, 0x80173E30u);
                        layout(s + 0x1200, 0x80173E28u, 0x80173E30u, 0x80173E18u, 0x80173E20u);
                    }
                }
            }
        }
    }
    int both = 0;
    if (W(s + 0x23E0) == 4) {
        both = W(s + 0x23E8) == 4;
        if (W(s + 0x23E8) == 5) {
            both = 1;
            W(s + 0x45F4) = 0;
            W(s + 0x4568) = 0;
        }
    }
    if (W(s + 0x23E0) == 5 && W(s + 0x23E8) == 4) {
        both = 1;
        W(s + 0x45F4) = 0;
        W(s + 0x4568) = 0;
    }
    if (both) {
        W(s + 0x4680) = 1;
        if (func_8000650C(W(MGR + 0x4FC), 0, 0) || func_8000650C(W(MGR + 0x4FC), 0, 1))
            return 0x10;
    } else {
        W(s + 0x4680) = both;
    }
    return 5;
}
}
