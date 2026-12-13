// Cabin special event update (0x8006B1E8). Plays the opening sounds on the ninth tick, steps the scenery (func_8006B0E0)
// and the animation list, sinks the five deck models and the two railings a little each tick, scrolls the water,
// moves the falling crates (nine 0x24-byte records at +8), and runs the flood (+0x1C14): the warning phase (0) shakes
// the camera and knocks everyone down three seconds before the water comes, then starts the splash effects; the
// rising phase (1 -> 2) raises the water on a cosine curve for 240 ticks, dropping crates as it passes their marks,
// bubbling every 32 ticks and drenching the scenery along the waterline; the draining phase (3) releases the
// players, waits 4 seconds (8 if someone was not under water), stops the effects and finally ends the event
// through its virtual finish call.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F5000u + (off))
#define GEO(b) (W(MGR + 0x1E8) + (b) * 0x9C)
#define NONE 0xC7

extern "C" {
void func_8004DFCC(uint32_t sfx, int id, void *pos, int a, int b, int c, int d, int e, float vol);
void func_8006B0E0(uint8_t *self);
void func_800AE684(uint32_t scene, uint32_t anim, uint32_t frame);
void func_800B1B00(uint32_t geometry, void *iter, int kind);
int func_800B1EC4(void *iter);
void func_8006A8AC(uint8_t *self, int a);
float func_800813EC(float a);                                          // cosf
int func_80031260(uint32_t scenery, float *pos, float radius);
void func_80030E64(uint32_t scenery, int object, int a, int b);
void func_8002AB00(uint32_t camera, uint16_t ticks, int a, float k);
void func_8007B7F4(void *sound, uint32_t bank, int id);
void func_8007C274(uint8_t *slot, void *sound);
void func_8007C2F0(void *sound);
void func_80046768(uint32_t player, int a);
uint8_t func_8002B2E8(uint32_t camera, uint8_t *a, uint8_t *b, int c, int d);
void func_8002B37C(uint32_t camera, int effect);
void func_8003BBE0(uint32_t player);
}

// Lowers every vertex of the model's mesh blocks by drop.
static void sink(uint32_t g, void *iter, uint16_t drop) {
    volatile uint8_t *it = (volatile uint8_t *)iter;
    func_800B1B00(g, iter, 4);
    while (func_800B1EC4(iter) != 0) {
        uint32_t n = *(volatile uint32_t *)(it + 0x34);
        uint32_t v = *(volatile uint32_t *)(it + 0x38);
        for (uint16_t j = 0; j < n; j++, v += 4)
            H(v + 2) = H(v + 2) - drop;
    }
}

extern "C" void func_8006B1E8(uint8_t *self) {
    uint32_t iter[0x10], pos[4], snd[8];
    if (W(MGR + 0x2D89C) != 0)
        W(self + 0x2E8) = 0;
    uint8_t t = B(self + 0x312);
    if (t <= 7) {
        B(self + 0x312) = t + 1;
    } else if (t == 8) {
        B(self + 0x312) = 9;
        func_8004DFCC(W(MGR + 0x2D888), 0x1B, 0, 0, 0, 0, 0, 0, K(0xE50));
        for (int j = 0; j < 3; j++)
            pos[j] = W(0x800F5E44u + j * 4);
        func_8004DFCC(W(MGR + 0x2D888), 0x31, pos, 0, 0, 0, 0, 0, K(0xE54));
    }
    func_8006B0E0(self);
    uint32_t rec = W(self + 0xB80);
    for (uint8_t k = 0; (int)k != (int)W(self + 0xB78); k++, rec += 0x20) {
        uint8_t *fr = self + 0xB8C + k * 4;
        func_800AE684(W(MGR + 0x2D87C) + 0x201C, rec, W(fr));
        if (B(self + 0x1C14) == 2) {
            uint32_t f = W(fr);
            if (f != W(rec + 4) || W(self + 0x2E8) == 0)
                W(fr) = f + 1;
        }
        if (W(fr) == W(rec + 8))
            W(fr) = W(rec + 4);
    }
    for (uint16_t i = 0; i != 5; i++) {
        uint32_t g = GEO(B(self + 0x1DD + i));
        uint16_t lift = 0x50;
        if (i == 2)
            lift = 0x60;
        else if (i == 3)
            lift = 0x20;
        sink(g, iter, lift >> 1);
        H(self + 0x2DE + i * 2) = lift + H(self + 0x2DE + i * 2);
    }
    func_8006A8AC(self, 1);
    float fall = K(0xE58), drift = K(0xE5C);
    for (uint16_t i = 0; i != 9; i++) {
        uint8_t *e = self + i * 0x24;
        if (W(e + 0x20) == 0)
            continue;
        F(e + 8) = F(e + 8) - fall;
        F(e + 0xC) = F(e + 0xC) + drift;
        F(e + 0x10) = F(e + 0x10) + F(e + 0x24);
    }
    sink(GEO(B(self + 0x1DA)), iter, 0x14);
    sink(GEO(B(self + 0x1D9)), iter, 0x14);
    H(self + 0x2DC) = H(self + 0x2DC) + 0x29;
    if (B(self + 0x1C14) == 2) {
        float x = (float)W(self + 0x2E8);
        float c = func_800813EC(x * K(0xE68) / K(0xE6C) / K(0xE70) * K(0xE74));
        float h = K(0xE7C) - c * K(0xE78);
        F(self + 0x1C10) = h;
        uint8_t n = B(self + 0x1D8);
        if (n <= 8) {
            float lo = K(0xE80);
            if (h >= lo && h <= K(0xE84)) {
                uint8_t mark = (int)((h - lo) / K(0xE88) * K(0xE8C));
                if (mark > n) {
                    W(self + 0x20 + B(0x80183200u + n) * 0x24) = 1;
                    B(self + 0x1D8) = B(self + 0x1D8) + 1;
                }
            }
        }
        float h2 = F(self + 0x1C10);
        if (h2 > K(0xE80) && h2 < K(0xE90) && (W(self + 0x2E8) & 0x1F) == 0)
            func_8004DFCC(W(MGR + 0x2D888), 0x18, 0, 0, 0, 0, 0, 0, K(0xE50));
    }
    if (B(self + 0x1C14) == 3 && W(self + 0x2E8) == 1) {
        for (uint8_t p = 0; (int)p != (int)B(MGR + 0x2D874); p++) {
            uint32_t o = p * 0xB400;
            if (W(MGR + o + 0xB8A8) != 0)
                func_8003BBE0(MGR + o + 0xE5C);
        }
    }
    if (B(self + 0x1C14) == 2) {
        volatile float *pp = (volatile float *)pos;
        pos[0] = W(self + 0x1C08);
        pos[1] = W(self + 0x1C0C);
        pos[2] = W(self + 0x1C10);
        pp[2] = pp[2] - K(0xE94);
        float step = K(0xE80);
        for (uint8_t k = 0; k != 10; k++) {
            pp[0] = pp[0] + step;
            int obj = func_80031260(W(MGR + 0x2D87C), (float *)pos, K(0xE98));
            if (obj != 0x63)
                func_80030E64(W(MGR + 0x2D87C), obj, 8, 0);
        }
    }
    switch (B(self + 0x1C14)) {
    case 0: {
        uint32_t ts = TICKS_PER_SEC;
        if ((int)W(self + 0x2E8) == (int)(W(self + 0x2EC) - ts * 3)) {
            func_8002AB00(W(MGR + 0x2D878), (uint16_t)(ts * 9), 5, K(0xE9C));
            func_8007B7F4(snd, W(MGR + 0x2D894), 0);
            func_8007C274(self + 0xC10, snd);
            func_8007C2F0(snd);
            W(self + 0xC0C) = 1;
            for (uint8_t p = 0; p <= 3; p++) {
                uint32_t o = p * 0xB400;
                if (W(MGR + o + 0xB8A8) != 0)
                    func_80046768(MGR + o + 0x8D10, 4);
            }
        }
        uint32_t c = W(self + 0x2E8) + 1;
        W(self + 0x2E8) = c;
        if (c != W(self + 0x2EC))
            break;
        B(self + 0x1C14) = 1;
        W(self + 0x2E8) = 0;
        if (B(self + 0x310) == NONE)
            B(self + 0x310) = func_8002B2E8(W(MGR + 0x2D878), self + 0x2F8, self + 0x2F8, 1, 0);
        if (B(self + 0x311) == NONE)
            B(self + 0x311) = func_8002B2E8(W(MGR + 0x2D878), self + 0x304, self + 0x304, 1, 0);
        break;
    }
    case 1:
        B(self + 0x1C14) = 2;
        W(self + 0x2E8) = 0;
        func_8004DFCC(W(MGR + 0x2D888), 0x17, 0, 0, 0, 0, 0, 0, K(0xE50));
        break;
    case 2: {
        uint32_t c = W(self + 0x2E8) + 1;
        W(self + 0x2E8) = c;
        if (c != 0xF0)
            break;
        B(self + 0x1C14) = 3;
        int all = 1;
        uint32_t m = MGR;
        uint8_t count = B(m + 0x2D874);
        for (uint8_t p = 0; p < count; p++)
            if (W(m + p * 0xB400 + 0xB8A8) != 0 && W(W(m + 0x2D888) + 0x88 + p * 4) == 0)
                all = 0;
        W(self + 0x2E8) = all ? TICKS_PER_SEC * 4 : TICKS_PER_SEC * 8;
        W(self + 0x2F0) = W(self + 0x2E8) - 0x78;
        break;
    }
    case 3: {
        uint32_t c = W(self + 0x2E8) - 1;
        W(self + 0x2E8) = c;
        if (c == W(self + 0x2F0)) {
            uint8_t e = B(self + 0x310);
            if (e != NONE) {
                func_8002B37C(W(MGR + 0x2D878), e);
                B(self + 0x310) = NONE;
            }
            e = B(self + 0x311);
            if (e != NONE) {
                func_8002B37C(W(MGR + 0x2D878), e);
                B(self + 0x311) = NONE;
            }
        } else if (c == 0) {
            W(self + 0x2F4) = 0;
            uint32_t vt = W(self);
            ((void (*)(uint8_t *))W(vt + 0x1C))(self + (int16_t)H(vt + 0x18));
        }
        break;
    }
    }
}
