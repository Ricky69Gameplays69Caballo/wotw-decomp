// Front-end slot selector control (0x80011730 set state, 0x800118A8 render). The control has a caption label at
// +0x17C, a second label at +0x208, six slot icons (sprites at +0x74 + i * 0x2C, using the "filled" image +0x294 for
// slots up to the team's member count and the "empty" image +0x2A4 beyond), a wide-layout flag at +0x2B8, the team
// index at +0x2B4 and a state byte at +0x2B5 (0 = slots shown, otherwise only the labels).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_8001083C(uint8_t *label, int text);
void func_8001085C(uint8_t *label);                                     // FE_CLabel::Render
void func_80010684(void *bitmap);                                       // FE_CBitmap::FE_CBitmap
void func_80010700(void *bitmap, uint32_t gds, const char *shader);
int func_800103A0(void *sprite);                                        // sprite width in texels
int func_80010378(void *sprite);                                        // sprite height in texels
uint32_t func_800B6A90(void);                                           // screen width
uint32_t func_800B6A98(void);                                           // screen height
void func_8001034C(void *sprite, float sx, float sy);                   // sprite scale
void func_80010740(void *bitmap);                                       // FE_CBitmap::Render
void func_800106D0(void *bitmap, int flags);                            // FE_CBitmap::~FE_CBitmap
void func_80010108(uint8_t *sprite);                                    // draw sprite
}

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

// Set the state; the caption shows text 0x42 (state 0) or 0x74 + state - 1.
extern "C" void func_80011730(uint8_t *self, int state) {
    uint8_t *label = self + 0x17C;
    B(self + 0x2B5) = state;
    static const int text[5] = {0x42, 0x74, 0x75, 0x76, 0x77};
    if ((uint32_t)state > 4)
        return;
    float size;
    if (state == 0)
        size = W(self + 0x2B8) != 0 ? F(0x800F13CCu) : F(0x800F13D0u);
    else
        size = F(0x800F13D4u);
    func_80010E74(label, size);
    func_8001084C(label, 1);
    func_8001083C(label, text[state]);
}

#define PULSE F(0x801736DCu)
#define PULSE_STEP B(0x801736E0u)

static void place_caption(uint8_t *self) {
    if (W(self + 0x2B8) != 0) {
        F(self + 0x1B8) = F(self + 0x3C) + F(0x800F13D8u);
        F(self + 0x1BC) = F(self + 0x40) - F(0x800F13DCu);
    } else {
        F(self + 0x1B8) = F(self + 0x3C) + F(0x800F13E0u);
        F(self + 0x1BC) = F(self + 0x40) - F(0x800F13E4u);
        func_8001085C(self + 0x17C);
    }
}

extern "C" void func_800118A8(uint8_t *self) {
    if (W(self + 0x44) == 0)
        return;
    if (B(self + 0x2B5) != 0) {
        place_caption(self);
        F(self + 0x244) = F(self + 0x1B8);
        F(self + 0x248) = F(self + 0x1BC) + F(0x800F13E8u);
        func_8001085C(self + 0x208);
        return;
    }
    place_caption(self);
    if (W(self + 0x2B8) != 0 && W(self + 0x4C) != 0) {
        uint8_t bm[0xA0];
        uint8_t *sprite = bm + 0x74;
        func_80010684(bm);
        if (W(0x801A5BFCu) != 0)
            func_80010700(bm, W(MGR + 0x518) + 0x468, (const char *)0x800F1320u);
        else
            func_80010700(bm, W(MGR + 0x518) + 0x468, (const char *)0x800F1328u);
        int texw = func_800103A0(sprite);
        int texh = func_80010378(sprite);
        float bw = F(0x800F13ECu), bh = F(0x800F13F0u);
        uint32_t sw = func_800B6A90();
        float t = ((float)sw * bw) / (float)texw;
        float sx = t + t;
        uint32_t sh = func_800B6A98();
        float u = ((float)sh * bh) / (float)texh;
        float sy = u + u;
        float widest = F(0x800F1408u);
        if (sx > widest)
            sx = widest;
        float scale = F(0x800F140Cu);
        if (PULSE == scale) {
            uint8_t n = PULSE_STEP + 1;
            PULSE_STEP = n;
            scale = ((float)(int)n * F(0x800F1410u)) / F(0x800F1414u) + scale;
            if (n == 0xF) {
                PULSE_STEP = 0x19;
                PULSE = F(0x800F1418u);
            }
        } else {
            uint8_t n = PULSE_STEP - 1;
            float one = scale;
            PULSE_STEP = n;
            scale = ((float)(int)n * F(0x800F1410u)) / F(0x800F141Cu) + scale;
            if (n == 0) {
                PULSE = one;
                PULSE_STEP = n;
            }
        }
        F(bm + 0x3C) = F(self + 0x3C) + F(0x800F13D8u);
        F(bm + 0x40) = F(self + 0x40);
        W(bm + 0x44) = 1;
        func_8001034C(sprite, sx * scale, sy * scale);
        func_80010740(bm);
        func_800106D0(bm, 2);
    }
    float wide_step = F(0x800F1420u), wide_x = F(0x800F1424u);
    float step = F(0x800F1428u), x0 = F(0x800F142Cu);
    for (uint8_t i = 0; i != 6; i++) {
        uint32_t off = i * 0x2C;
        if (i <= B(W(MGR + 0x518) + 0x564 + B(self + 0x2B4) * 0x17))
            W(self + 0x9C + off) = (uint32_t)(self + 0x294);
        else
            W(self + 0x9C + off) = (uint32_t)(self + 0x2A4);
        float x;
        if (W(self + 0x2B8) != 0)
            x = fmadds((float)(int)i, wide_step, F(self + 0x3C)) + wide_x;
        else
            x = fmadds((float)(int)i, step, F(self + 0x3C)) + x0;
        F(self + 0x94 + off) = x;
        F(self + 0x98 + off) = F(self + 0x40);
        func_80010108(self + off + 0x74);
    }
}
