// Front-end team setup screen, continued: enter (0x8001F108), warning box (0x8001F698) and validation (0x8001F840).
// Warnings: 2 no human player, 3 fewer than two teams, 4 a single human without CPU players, and in the two-team
// "own pad" mode 5 teams not two-by-two, 6 a pad used more than twice, 7 a pad on both sides of a team pair.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define PADS W(MGR + 0x4FC)
#define L(off) F(0x80173D00u + (off))
#define K(off) F(0x800F2000u + (off))

struct PSR_FORMATTED_TEXT_DATA;

extern "C" {
void func_80010844(uint8_t *label, int text);
void func_8001083C(uint8_t *label, int text);
void func_80010660(uint8_t *label, const char *s);
void func_80010700(uint8_t *bitmap, uint32_t gds, const char *shader);
void func_8001034C(uint8_t *sprite, float sx, float sy);
int func_800066C8(uint32_t pads, int pad);                             // pad connected
void func_80012AC0(uint8_t *control, int v);
void func_80012A88(uint8_t *control, int v);
void func_80010E74(uint8_t *label, float size);
void func_800123A8(uint8_t *control);
void func_80012358(uint8_t *control);
void func_800204AC(uint8_t *self, int panel);
void func_8001FC80(uint8_t *self);
const char *func_8000FFD4(int id);                                     // localised text
char *func_80082AD4(char *dst, const char *src);                       // strcpy
void func_8000AF7C(uint32_t fonts, const void *color);
void func_8000AF6C(uint32_t fonts, int flags);
void func_8000AF74(uint32_t fonts, float size);
void func_800B44EC(int a, int b, uint32_t *color, float x0, float y0, float x1, float y1);   // filled box
void func_8000B91C(PSR_FORMATTED_TEXT_DATA *d, float x, float y, const char *fmt, ...);   // TJ_RenderFormattedString
void *func_80082874(void *p, int c, uint32_t n);                       // memset
}

typedef void (*VFn)(uint32_t self);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);

static inline void vcall70(uint8_t *obj) {
    uint32_t vt = W(obj + 0x70);
    ((VFn)W(vt + 0x24))((uint32_t)obj + SH(vt + 0x20));
}

extern "C" void func_8001F108(uint8_t *self) {
    B(self + 0xAC) = 0;
    W(self + 0x6454) = 0;
    func_80010844(self + 0x20, 0xAE);
    func_8001083C(self + 0xB0, W(FE + 0x5D0) != 0 ? 0xDD : 0xDC);
    W(self + 0x6164) = 1;
    func_80010660(self + 0x6110, (const char *)0x80173D74u);
    static const uint16_t bitmap_off[4] = {0x1CC, 0x26C, 0x30C, 0x3AC};
    static const uint32_t shader[4] = {0x800F22C8u, 0x800F22D0u, 0x800F22D8u, 0x800F22E0u};
    for (int k = 0; k < 4; k++) {
        func_80010700(self + bitmap_off[k], FE + 0x468, (const char *)shader[k]);
        func_8001034C(self + bitmap_off[k] + 0x74, K(0x2E8), K(0x2EC));
    }
    for (int k = 0; k < 4; k++) {
        func_80010844(self + 0x330C + k * 0x90, 0xBA + k);
        B(self + 0x3398 + k * 0x90) = k;
    }
    for (int i = 0; i <= 3; i++) {
        uint8_t *slot = self + 0x8AC + i * 0x8F0;
        uint8_t *panel = self + 0x2E9C + i * 0x90;
        if (func_800066C8(PADS, i) == 1) {
            uint32_t vt = W(self + 0x1C);
            ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), slot, (uint8_t)i);
        }
        W(self + 0x641C + i * 4) = i;
        W(self + 0x642C + i * 4) = 1;
        B(FE + 0x56B + i * 0x17) = 0;
        func_80012AC0(slot, 0);
        func_80012A88(slot, 0);
        if (func_800066C8(PADS, i) == 1) {
            func_80010844(panel, 0xB4);
            B(self + 0x2F28 + i * 0x90) = 0;
        } else {
            func_80010844(panel, 0x76);
            B(self + 0x2F28 + i * 0x90) = 1;
        }
        B(FE + 0x564 + i * 0x17) = 0;
        vcall70(self + 0x377C + i * 0x2BC);
        if (func_800066C8(PADS, i) == 0)
            W(self + 0x61E0 + i * 0xA0) = 0;
        W(self + 0x2CB0 + i * 0x8C) = 0;
        W(self + 0x3120 + i * 0x8C) = 0;
        W(self + 0x3590 + i * 0x8C) = 0;
        for (int k = 0; k < 4; k++)
            func_80010844(self + 0x330C + k * 0x90, 0xBE + k);
        F(self + 0x48C + i * 0x8C) = K(0x2F0);
        F(self + 0x8EC + i * 0x8F0) = K(0x2F4);
        F(self + 0x2EDC + i * 0x90) = K(0x2F8);
        F(self + 0x334C + i * 0x90) = K(0x2FC);
        F(self + 0x37BC + i * 0x2BC) = K(0x300);
        func_80010E74(panel, L(0x6C));
        func_80010E74(self + 0x330C + i * 0x90, L(0x70));
        uint8_t *box = self + 0x426C + i * 0x740;
        vcall70(box);
        func_800123A8(box);
        W(self + 0x42B0 + i * 0x740) = 1;
        func_80012358(box);
    }
    F(self + 0x5C) = L(0x5C);
    func_80010E74(self + 0x20, L(0x68));
    func_80010E74(self + 0x13C, K(0x304));
    float x = K(0x308);
    float y = L(0x60) + x;
    F(self + 0xF0) = L(0x58);
    F(self + 0x60) = y;
    F(self + 0x17C) = x;
    F(self + 0x60C4) = K(0x30C);
    F(self + 0x6150) = K(0x310);
    F(self + 0x5FAC) = K(0x30C);
    F(self + 0x6038) = K(0x30C);
    for (int k = 0; k < 4; k++)
        func_800204AC(self, k);
    func_8001FC80(self);
}

extern "C" void func_8001F698(uint8_t *self, int warning) {
    struct {
        uint32_t color[4];
        char line1[0x100];
        char line2[0x100];
    } f;
    for (int k = 0; k < 4; k++)
        f.color[k] = W(0x800F2314u + k * 4);
    const char *msg = 0;
    switch (warning) {
    case 1: msg = func_8000FFD4(0xCE); break;
    case 2: msg = func_8000FFD4(0xCF); break;
    case 3: msg = func_8000FFD4(0xD0); break;
    case 4: msg = func_8000FFD4(0xD1); break;
    case 5: msg = func_8000FFD4(0xD2); break;
    case 6: msg = func_8000FFD4(0xD3); break;
    case 7: msg = func_8000FFD4(0xD4); break;
    }
    const char *hint = func_8000FFD4(0x91);
    func_80082AD4(f.line1, msg);
    func_80082AD4(f.line2, hint);
    func_8000AF7C(W(MGR + 0x514), (const void *)0x80173D74u);
    func_8000AF6C(W(MGR + 0x514), 1);
    func_8000AF74(W(MGR + 0x514), K(0x330));
    float x = K(0x334), y = K(0x338);
    func_800B44EC(0, 0, f.color, x, x, y, y);
    func_8000B91C((PSR_FORMATTED_TEXT_DATA *)(W(MGR + 0x514) + 0x91C), K(0x324), K(0x328), f.line1);
    func_8000B91C((PSR_FORMATTED_TEXT_DATA *)(W(MGR + 0x514) + 0x91C), K(0x324), K(0x32C), f.line2);
}

extern "C" int func_8001F840(uint8_t *self) {
    struct {                    // mirrors sp+8 .. sp+0x34
        uint32_t grid[8];       // [pad][team] pairs (two teams)
        uint8_t members[4];     // sp+0x28: members per team
        uint8_t team2[4];       // sp+0x2C: members per team (two-team mode)
        uint8_t pad_use[4];     // sp+0x30: members per pad
    } f;
    volatile uint8_t *base = (volatile uint8_t *)&f;
    uint8_t mode = B(self + 0xAC);
    if (mode <= 1) {
        *(volatile uint32_t *)f.members = 0;
        uint8_t humans = 0, cpus = 0, teams = 0;
        for (int i = 0; i < 4; i++) {
            int type = (int8_t)B(self + 0x2F28 + i * 0x90);
            if (type == 0)
                humans++;
            if (type == 1)
                cpus++;
            if (type != 2)
                base[0x20 + (int8_t)B(self + 0x3398 + i * 0x90)]++;
        }
        for (int k = 0; k < 4; k++)
            if (base[0x20 + k] != 0)
                teams++;
        if (humans == 0)
            return 2;
        if (humans == 1 && cpus == 0)
            return 4;
        if (teams <= 1)
            return 3;
        return 0;
    }
    if ((int8_t)mode != 2)
        return 0;
    *(volatile uint16_t *)f.team2 = 0;
    *(volatile uint32_t *)f.pad_use = 0;
    func_80082874(f.grid, 0, 0x20);
    uint8_t players = 0;
    for (int i = 0; i < 4; i++) {
        uint8_t type = B(self + 0x2F28 + i * 0x90);
        int stype = (int8_t)type;
        if (stype != 1)
            players++;
        int team = (int8_t)B(self + 0x3398 + i * 0x90);
        base[0x24 + team]++;
        if ((uint8_t)(type - 3) <= 3) {
            int pad = stype - 3;
            base[0x28 + pad]++;
            *(volatile uint32_t *)(base + team * 4 + pad * 8) = 1;
        }
    }
    if (players == 0)
        return 2;
    if (!(base[0x24] == 2 && base[0x25] == 2))
        return 5;
    if (base[0x28] > 2 || base[0x29] > 2 || base[0x2A] > 2 || base[0x2B] > 2)
        return 6;
    volatile uint32_t *g = (volatile uint32_t *)base;
    if ((g[0] != 0 && g[1] != 0) || (g[2] != 0 && g[3] != 0) || (g[4] != 0 && g[5] != 0) || (g[6] != 0 && g[7] != 0))
        return 7;
    return 0;
}
