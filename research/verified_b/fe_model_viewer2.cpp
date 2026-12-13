// Front end: model viewer tick (0x80026914) and render (0x80026BD4), the human pad mask (0x80026E5C) and a
// screen initialisation (0x80026F14). The viewer counts frames (+0xF4): a sound plays at a fixed time, after a
// delay the animation frame counters (+0xD4 / +0xB4) advance and flag when the first list finished (+0x108); then
// any A press leaves (4) and after 30 seconds the demo starts (0x16). The render fades the models in and out
// (alpha +0x104) and draws every model of the scene.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define FE W(MGR + 0x518)
#define TICKS_PER_SEC W(0x800FC960u)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_8001598C(uint32_t fe, int v);
void func_8007AAAC(uint32_t bank, int sound);
int func_800068B8(uint32_t pads, int pad);
void func_80029ED8(void);
uint32_t func_80029FF0(void);
int func_8000650C(uint32_t pads, int button, int pad);                 // button pressed
void func_800143B4(uint8_t *self);
void func_800AE684(uint32_t scene, uint32_t anim, uint32_t frame);
void func_800AE6F4(uint32_t scene, uint32_t anim, uint32_t frame);
void func_800B1F58(uint32_t scene, uint32_t model, int alpha);
void func_800B8B68(uint32_t scene, uint32_t model);
void func_80009190(uint32_t p, int mask);
void func_8001083C(uint8_t *label, int text);
void func_80010844(uint8_t *label, int text);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_80010660(uint8_t *label, const char *s);
void func_80011420(uint8_t *control, int a, int b);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);
typedef void (*ChoiceFn)(uint32_t self, uint8_t *control, int k);

static inline float fmadds(float a, float b, float c) {
    float r;
    __asm__("fmadds %0, %1, %2, %3" : "=f"(r) : "f"(a), "f"(b), "f"(c));
    return r;
}

extern "C" int func_80026914(uint8_t *self) {
    func_8001598C(FE, 1);
    uint32_t t = W(self + 0xF4) + 1;
    float scale = K(0x540);
    float ft = (float)t;
    W(self + 0xF4) = t;
    if (ft == fmadds((float)TICKS_PER_SEC, scale, K(0x544)))
        func_8007AAAC(W(MGR + 0x2D894), 3);
    if ((float)W(self + 0xF4) > (float)TICKS_PER_SEC * scale) {
        uint32_t rec = W(W(self + 0xB0) + 8);
        for (uint8_t i = 0; (int)i != (int)W(W(self + 0xB0)); i++, rec += 0x20) {
            int f = W(self + 0xD4 + i * 4) + 1;
            W(self + 0xD4 + i * 4) = f;
            if (f == (int)W(rec + 8))
                W(self + 0x108) = 1;
        }
        rec = W(W(self + 0xB0) + 0x10);
        for (uint8_t i = 0; (int)i != (int)W(W(self + 0xB0) + 4); i++, rec += 0x20) {
            int f = W(self + 0xB4 + i * 4) + 1;
            W(self + 0xB4 + i * 4) = f;
            if (f == (int)W(rec + 8))
                W(self + 0x10C) = 1;
        }
        if (W(self + 0x108) != 0) {
            W(self + 0x64) = 1;
            for (int p = 0; p <= 1; p++)
                if (func_800068B8(W(MGR + 0x4FC), p) != 0)
                    func_80029ED8();
            if (func_80029FF0() == TICKS_PER_SEC * 30) {
                B(FE + 0x5BE) = 5;
                return 0x16;
            }
            for (int p = 0; p < 4; p++)
                if (func_8000650C(W(MGR + 0x4FC), 0, p) != 0)
                    return 4;
        }
    }
    return 0x14;
}

extern "C" void func_80026BD4(uint8_t *self) {
    func_800143B4(self);
    float t = (float)W(self + 0xF4);
    float fade = (float)TICKS_PER_SEC * K(0x550);
    float end = fade + K(0x554);
    if (t > end) {
        B(self + 0x104) = 0;
    } else if (t >= fade + K(0x558)) {
        B(self + 0x104) = (int)((end - t) * K(0x55C));
    } else {
        int a = B(self + 0x104) + 4;
        B(self + 0x104) = a;
        if (a & 0x80)
            B(self + 0x104) = 0x7F;
    }
    uint32_t rec = W(W(self + 0xB0) + 8);
    for (uint8_t i = 0; (int)i != (int)W(W(self + 0xB0)); i++, rec += 0x20)
        func_800AE684(W(self + 0xAC), rec, W(self + 0xD4 + i * 4));
    rec = W(W(self + 0xB0) + 0x10);
    for (uint8_t i = 0; (int)i != (int)W(W(self + 0xB0) + 4); i++, rec += 0x20)
        func_800AE6F4(W(self + 0xAC), rec, W(self + 0xB4 + i * 4));
    uint32_t models = W(W(self + 0xAC) + 8);
    uint32_t m0 = models + W(self + 0xF8) * 0x9C;
    uint32_t m1 = models + W(self + 0xFC) * 0x9C;
    uint32_t m2 = models + W(self + 0x100) * 0x9C;
    func_800B1F58(W(self + 0xAC), m0, B(self + 0x104));
    func_800B1F58(W(self + 0xAC), m1, B(self + 0x104));
    if ((float)W(self + 0xF4) < (float)TICKS_PER_SEC * K(0x550))
        func_800B1F58(W(self + 0xAC), m2, B(self + 0x104));
    else
        func_800B1F58(W(self + 0xAC), m2, 0x7F);
    for (int i = 0; i != (int)W(W(self + 0xAC)); i++)
        func_800B8B68(W(self + 0xAC), W(W(self + 0xAC) + 8) + i * 0x9C);
}

// Bit mask of the pads that human team members use, handed to the controller rumble / input layer.
extern "C" void func_80026E5C(void) {
    uint8_t mask = 0;
    uint32_t fe = FE;
    uint8_t teams = B(fe + 0x5BC);
    for (uint8_t t = 0; t < teams; t++) {
        uint32_t rec = fe + 0x560 + t * 0x17;
        uint8_t n = B(rec + 3);
        for (uint8_t j = 0; j < n; j++)
            if (B(rec + j) == 0)
                mask |= 1 << B(rec + 0xE + j);
    }
    func_80009190(MGR + 0x500, mask);
}

static inline void add(uint8_t *self, uint8_t *control) {
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), control);
}

extern "C" void func_80026F14(uint8_t *self) {
    uint8_t *title = self + 0x140;
    func_8001083C(title, 0xD9);
    float x = K(0x56C);
    F(self + 0x17C) = x;
    F(self + 0x180) = K(0x570);
    func_80010E74(title, K(0x574));
    func_8001084C(title, 1);
    func_80010660(title, (const char *)0x80173E38u);
    W(self + 0x194) = 0;
    W(self + 0x184) = 1;
    add(self, title);
    func_80011420(self + 0x1CC, 0x4A, 0x4B);
    add(self, self + 0x1CC);
    func_8001083C(self + 0x20, 0xDA);
    F(self + 0x5C) = x;
    F(self + 0x60) = K(0x578);
    func_80010E74(self + 0x20, K(0x57C));
    func_8001084C(self + 0x20, 1);
    func_80010660(self + 0x20, (const char *)0x80173E38u);
    W(self + 0x74) = 0;
    W(self + 0x64) = 1;
    B(self + 0xAC) = 3;
    func_80010844(self + 0x20, 0x62);
    add(self, self + 0x20);
    func_8001083C(self + 0xB0, 0xDB);
    F(self + 0xEC) = x;
    F(self + 0xF0) = K(0x580);
    func_80010E74(self + 0xB0, K(0x57C));
    func_8001084C(self + 0xB0, 1);
    func_80010660(self + 0xB0, (const char *)0x80173E38u);
    W(self + 0x104) = 0;
    W(self + 0xF4) = 1;
    add(self, self + 0xB0);
    uint32_t vt = W(self + 0x1C);
    ((ChoiceFn)W(vt + 0x54))((uint32_t)self + SH(vt + 0x50), self + 0x20, 0);
}
