// Front-end arena grid control (0x80012434 init, 0x800124F8 render, 0x800125EC update). Eleven arena icons
// (sprites +0x74 + i * 0x2C, colours +0x258 + i * 0x10, shaders named at 0x80173758 + i * 5), a cursor label at
// +0x308, the highlighted arena +0x8ED, the fade step +0x8EE (signed) and a wobble animation of the highlighted icon
// (phase +0x8DC, speed +0x8D8, amplitude +0x8E0, base scale +0x8E4 / +0x8E8). Arenas whose unlock flag
// W(0x801A5B8C + i * 4) is clear are drawn black.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define ICON(self, i) ((self) + 0x74 + (i) * 0x2C)
#define SHADER(i) ((const char *)(0x80173758u + (i) * 5))

extern "C" {
void func_800101B8(uint8_t *sprite, uint32_t gds);                     // C2DSprite::setGDS
void func_800100CC(uint8_t *sprite, const char *shader);               // C2DSprite::setCurrentShader
void func_80011094(uint8_t *label);
void func_80010108(uint8_t *sprite);                                   // draw sprite
void func_80011194(uint8_t *label);
float func_800814EC(float x);                                          // sinf
void func_8001034C(uint8_t *sprite, float sx, float sy);               // sprite scale
}

extern "C" void func_80012434(uint8_t *self) {
    float amplitude = F(0x800F1460u), speed = F(0x800F1464u);
    for (int i = 0; i <= 10; i++) {
        uint8_t *icon = ICON(self, i);
        uint8_t *color = self + 0x258 + i * 0x10;
        W(icon + 0x28) = (uint32_t)color;
        func_800101B8(icon, W(MGR + 0x518) + 0x468);
        func_800100CC(icon, SHADER(i));
        W(color + 0) = 0x80;
        W(color + 4) = 0x80;
        W(color + 8) = 0x80;
        W(color + 0xC) = 0;
        F(self + 0x8E0) = amplitude;
        F(self + 0x8DC) = amplitude;
        F(self + 0x8D8) = speed;
    }
}

extern "C" void func_800124F8(uint8_t *self) {
    if (W(self + 0x44) == 0)
        return;
    if (W(self + 0x4C) != 0) {
        F(self + 0x344) = F(self + 0x3C);
        F(self + 0x348) = F(self + 0x40);
        func_80011094(self + 0x308);
    }
    for (int i = 0; i < 11; i++) {
        uint32_t color = W(self + 0x9C + i * 0x2C);
        if (W(color + 0xC) == 0)
            continue;
        uint32_t level = W(0x801A5B8Cu + i * 4) == 0 ? 0 : 0x80;
        W(color + 8) = level;
        W(color + 0) = level;
        W(color + 4) = level;
        uint8_t *icon = ICON(self, i);
        F(icon + 0x20) = F(self + 0x3C);
        F(icon + 0x24) = F(self + 0x40);
        func_800100CC(icon, SHADER(i));
        func_80010108(icon);
    }
}

extern "C" void func_800125EC(uint8_t *self) {
    if (W(self + 0x4C) != 0)
        func_80011194(self + 0x308);
    float period = F(0x800F1468u), turn = F(0x800F146Cu), decay = F(0x800F1470u);
    float limit = F(0x800F1474u), brake = F(0x800F1478u), boost = F(0x800F147Cu);
    for (int i = 0; i <= 10; i++) {
        uint8_t *icon = ICON(self, i);
        uint32_t off = i * 0x2C;
        if (B(self + 0x8ED) == i) {
            if (W(self + 0x44) == 0)
                continue;
            float s = func_800814EC((F(self + 0x8DC) / period) * turn);
            float speed = F(self + 0x8D8);
            float phase = F(self + 0x8DC) + speed;
            float amp = F(self + 0x8E0);
            F(self + 0x8DC) = phase;
            float next;
            if (amp <= decay && phase > limit)
                next = speed * brake;
            else
                next = F(self + 0x8D8) * boost;
            F(self + 0x8D8) = next;
            float wrap = F(0x800F1480u);
            phase = F(self + 0x8DC);
            if (phase > wrap) {
                F(self + 0x8DC) = phase - wrap;
                float a = F(self + 0x8E0) - decay;
                float floor_ = F(0x800F1484u);
                F(self + 0x8E0) = a;
                if (a < floor_)
                    F(self + 0x8E0) = floor_;
            }
            float zero = F(0x800F1484u);
            float d = F(self + 0x8E0) * s;
            float sx = F(self + 0x8E4);
            if (!(sx < zero))
                sx = sx - d;
            else
                sx = sx - -d;
            func_8001034C(icon, sx, F(self + 0x8E8) + d);
            uint32_t color = W(self + 0x9C + off);
            uint32_t a = W(color + 0xC);
            if (a > 0x7F)
                continue;
            W(color + 0xC) = a + SB(self + 0x8EE);
            color = W(self + 0x9C + off);
            if (W(color + 0xC) > 0x7F)
                W(color + 0xC) = 0x80;
        } else {
            uint32_t color = W(self + 0x9C + off);
            uint32_t a = W(color + 0xC);
            if (a != 0)
                W(color + 0xC) = a - SB(self + 0x8EE);
        }
    }
}
