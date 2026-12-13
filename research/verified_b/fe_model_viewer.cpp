// Front end: model viewer screen initialisation (0x800266F8). Picks the front end's scene and its animation table
// (FE+0x4C8 / +0x50C with the alternate shader set W(0x801A5BFC), otherwise FE+0x498 / +0x4F8), looks up three
// models by name (0x800F2514 / 0x800F251C / 0x800F2524), starts the table's two animation lists (records of 0x20
// bytes; their ids are kept at +0xD4 and +0xB4) and shows the first two models at full alpha.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F2000u + (off))

extern "C" {
void func_80029ED8(void);
void func_80010E74(uint8_t *label, float size);
void func_8001084C(uint8_t *label, int v);
void func_8001083C(uint8_t *label, int text);
int func_800B6CC8(uint32_t scene, const char *name);                    // model index by name
void func_800AE684(uint32_t scene, uint32_t anim);
void func_800AE6F4(uint32_t scene, uint32_t anim);
void func_800B1F58(uint32_t scene, uint32_t model, int alpha);
}

typedef void (*AddFn)(uint32_t self, uint8_t *control);

extern "C" void func_800266F8(uint8_t *self) {
    uint32_t fe;
    if (W(0x801A5BFCu) != 0) {
        fe = W(MGR + 0x518);
        W(self + 0xAC) = fe + 0x4C8;
        W(self + 0xB0) = W(MGR + 0x518) + 0x50C;
    } else {
        fe = W(MGR + 0x518);
        W(self + 0xAC) = fe + 0x498;
        W(self + 0xB0) = W(MGR + 0x518) + 0x4F8;
    }
    func_80029ED8();
    uint8_t *label = self + 0x20;
    F(self + 0x5C) = K(0x52C);
    F(self + 0x60) = K(0x530);
    func_80010E74(label, K(0x534));
    W(self + 0x64) = 0;
    W(self + 0x74) = 1;
    func_8001084C(label, 1);
    func_8001083C(label, 0x108);
    uint32_t vt = W(self + 0x1C);
    ((AddFn)W(vt + 0x3C))((uint32_t)self + SH(vt + 0x38), label);
    W(self + 0xF8) = func_800B6CC8(W(self + 0xAC), (const char *)0x800F2514u);
    W(self + 0xFC) = func_800B6CC8(W(self + 0xAC), (const char *)0x800F251Cu);
    W(self + 0x100) = func_800B6CC8(W(self + 0xAC), (const char *)0x800F2524u);
    uint32_t rec = W(W(self + 0xB0) + 8);
    for (uint8_t i = 0; (int)i != (int)W(W(self + 0xB0)); i++, rec += 0x20) {
        W(self + 0xD4 + i * 4) = W(rec + 4);
        func_800AE684(W(self + 0xAC), rec);
    }
    W(self + 0x108) = 0;
    rec = W(W(self + 0xB0) + 0x10);
    for (uint8_t i = 0; (int)i != (int)W(W(self + 0xB0) + 4); i++, rec += 0x20) {
        W(self + 0xB4 + i * 4) = W(rec + 4);
        func_800AE6F4(W(self + 0xAC), rec);
    }
    uint32_t scene = W(self + 0xAC);
    B(self + 0x104) = 0;
    W(self + 0x10C) = 0;
    W(self + 0xF4) = 0;
    uint32_t models = W(scene + 8);
    uint32_t second = models + W(self + 0xFC) * 0x9C;
    func_800B1F58(scene, models + W(self + 0xF8) * 0x9C, 0x7F);
    func_800B1F58(W(self + 0xAC), second, 0x7F);
}
