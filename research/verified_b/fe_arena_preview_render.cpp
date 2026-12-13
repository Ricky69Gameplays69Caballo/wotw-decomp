// Front-end arena preview render (0x800132D8, func_800132D8). Draws the backdrop model (+0x144), the three layer
// models of the current arena (tables +0x74 / +0xA8 / +0xDC indexed by arena, at the corner positions +0x148 / +0x160
// / +0x178) and its fading overlay (+0x110, alpha +0x1B0), the arena name while idle, and during a transition the
// layers of the incoming arena +0x1B2 at the second corner set (+0x154 / +0x16C / +0x184).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

struct PSR_FORMATTED_TEXT_DATA;

extern "C" {
void func_800B8B68(uint32_t scene, uint32_t model);                    // add model to the render list
void func_800B1F58(uint32_t scene, uint32_t model, int alpha);
int func_8001006C(void);
const char *func_8000FFD4(int id);                                     // localised text
void func_8000B91C(PSR_FORMATTED_TEXT_DATA *d, float x, float y, const char *fmt, ...);   // TJ_RenderFormattedString
}

static inline void place(uint32_t slot, float x, float y, float z, float scale, float w) {
    F(W(slot) + 0x40) = x;
    F(W(slot) + 0x44) = y;
    F(W(slot) + 0x48) = z;
    uint32_t m = W(slot);
    F(m + 0x10) = F(W(m) + 0x2C) * scale;
    m = W(slot);
    F(m + 0x24) = F(W(m) + 0x2C) * scale;
    m = W(slot);
    F(m + 0x38) = F(W(m) + 0x2C) * scale;
    F(W(slot) + 0x4C) = w;
    func_800B8B68(W(MGR + 0x518) + 0x438, W(slot));
}

extern "C" void func_800132D8(uint8_t *self) {
    float scale = F(0x800F14E8u), w = F(0x800F14ECu);
    float back = F(0x800F14E0u);
    place((uint32_t)(self + 0x144), back, back, F(0x800F14E4u), scale, w);
    uint32_t arena = B(W(MGR + 0x518) + 0x5BD);
    place((uint32_t)(self + 0x74 + arena * 4), F(self + 0x148), F(self + 0x14C), F(0x800F14F0u), scale, w);
    place((uint32_t)(self + 0xA8 + arena * 4), F(self + 0x160), F(self + 0x164), F(0x800F14F4u), scale, w);
    place((uint32_t)(self + 0xDC + arena * 4), F(self + 0x178), F(self + 0x17C), F(0x800F14F8u), scale, w);
    uint32_t overlay = (uint32_t)(self + 0x110 + arena * 4);
    F(W(overlay) + 0x40) = F(self + 0x178);
    F(W(overlay) + 0x44) = F(self + 0x17C);
    F(W(overlay) + 0x48) = F(0x800F14FCu);
    F(W(overlay) + 0x4C) = w;
    func_800B1F58(W(MGR + 0x518) + 0x438, W(overlay), B(self + 0x1B0));
    func_800B8B68(W(MGR + 0x518) + 0x438, W(overlay));
    if (func_8001006C() != 0 && B(self + 0x1B1) == 0) {
        struct {
            uint32_t color[4];
            struct {
                uint32_t font;
                float size;
                uint32_t *color;
                uint16_t flags;
                uint16_t pad;
            } text;
        } f;
        for (int k = 0; k < 4; k++)
            f.color[k] = W(0x800F14D0u + k * 4);
        uint32_t td = W(MGR + 0x514) + 0x91C;
        uint32_t *t = (uint32_t *)&f.text;
        for (int k = 0; k < 4; k++)
            t[k] = W(td + k * 4);
        f.text.flags = 1;
        f.color[3] = B(self + 0x1B0);
        f.text.color = f.color;
        f.text.size = F(0x800F1500u);
        const char *name = func_8000FFD4(B(0x801737A8u + arena));
        func_8000B91C((PSR_FORMATTED_TEXT_DATA *)&f.text, F(0x800F1504u), F(0x800F1508u), name);
    }
    if (B(self + 0x1B1) == 0)
        return;
    place((uint32_t)(self + 0x74 + B(self + 0x1B2) * 4), F(self + 0x154), F(self + 0x158), F(0x800F14F0u), scale, w);
    place((uint32_t)(self + 0xA8 + B(self + 0x1B2) * 4), F(self + 0x16C), F(self + 0x170), F(0x800F14F4u), scale, w);
    place((uint32_t)(self + 0xDC + B(self + 0x1B2) * 4), F(self + 0x184), F(self + 0x188), F(0x800F14F8u), scale, w);
}
