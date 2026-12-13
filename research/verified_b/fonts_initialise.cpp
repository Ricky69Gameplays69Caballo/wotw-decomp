// CFonts::Initialise (0x8000AB50, Initialise__6CFonts). Like the font table builder at 0x8000A85C (fonts_tables.cpp)
// but for the textures at MGR+0x90 and three fonts: the 124-glyph main font (slots +0x10, map +0x810, scaled by
// func_800B6D88), the 50-glyph small font (slots +0x2578, map +0x2D78) and a second 124-glyph font with its own
// texture (slots +0x1C5C, map +0x245C). As in the original, the first two fonts store their height only into the
// first slot; the third stores it per slot. Six text objects follow.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void *func_80082874(void *p, int c, uint32_t n);                 // memset
uint16_t func_800B6C24(uint32_t textures, const char *name);     // texture height by name
void func_800B6D88(uint8_t *font, int n, float a, float b, float c, float d);
void func_800101B8(uint8_t *text, uint32_t textures);            // text object init
void func_800100CC(uint8_t *text, const char *name);             // text object bind
}

static inline uint32_t upper_slot(uint32_t c) {
    if (B(0x800F6CA1u + c) & 2)         // lower case
        c -= 0x20;
    return c;
}

extern "C" void Initialise__6CFonts(uint8_t *obj) {
    uint8_t *map = obj + 0x810;
    func_80082874(map, 0xFF, 0x100);
    uint16_t height = func_800B6C24(MGR + 0x90, (const char *)0x800F0C9Cu);
    const uint8_t *rec = (const uint8_t *)0x800FC5F8u;
    for (int i = 0; i < 0x7C; i++, rec += 5) {
        uint8_t *slot = obj + i * 0x10;
        map[rec[0]] = i;
        map[upper_slot(rec[0])] = i;
        W(slot + 0x10) = MGR + 0x90;
        H(obj + 0x14) = height;
        H(slot + 0x16) = rec[1];
        H(slot + 0x18) = rec[2];
        H(slot + 0x1A) = rec[3];
        H(slot + 0x1C) = rec[4];
    }
    float s = F(0x800F0CF0u);
    float c = F(0x800F0CF4u), d = F(0x800F0CF8u);
    H(obj + 0x910) = 0x1E;
    H(obj + 0x912) = 0xA;
    H(obj + 0x914) = 0;
    H(obj + 0xC) = 0;
    W(obj + 0x924) = 0;
    H(obj + 0x928) = 0;
    W(obj + 8) = 0;
    F(obj + 0x918) = F(0x800F0CE8u);
    F(obj + 0x920) = F(0x800F0CECu);
    W(obj + 0) = (uint32_t)(obj + 0x10);
    W(obj + 0x91C) = (uint32_t)(obj + 0x10);
    F(obj + 4) = s;
    func_800B6D88(obj, 3, s, s, c, d);

    map = obj + 0x2D78;
    func_80082874(map, 0xFF, 0x100);
    rec = (const uint8_t *)0x800FC864u;
    for (int i = 0; i < 0x32; i++, rec += 5) {
        uint8_t *slot = obj + i * 0x10;
        map[rec[0]] = i;
        W(obj + 0x2578 + i * 0x10) = MGR + 0x90;
        H(obj + 0x257C) = height;
        H(slot + 0x257E) = rec[1];
        H(slot + 0x2580) = rec[2];
        H(slot + 0x2582) = rec[3];
        H(slot + 0x2584) = rec[4];
    }
    H(obj + 0x2E78) = 0x11;
    H(obj + 0x2E7A) = 0xA;
    F(obj + 0x2E80) = F(0x800F0CE8u);
    H(obj + 0x2E7C) = 0;

    map = obj + 0x245C;
    func_80082874(map, 0xFF, 0x100);
    height = func_800B6C24(MGR + 0x90, (const char *)0x800F0CE0u);
    rec = (const uint8_t *)0x800FC5F8u;
    for (int i = 0; i < 0x7C; i++, rec += 5) {
        uint8_t *slot = obj + i * 0x10;
        map[rec[0]] = i;
        map[upper_slot(rec[0])] = i;
        W(obj + 0x1C5C + i * 0x10) = MGR + 0x90;
        H(slot + 0x1C60) = height;
        H(slot + 0x1C62) = rec[1];
        H(slot + 0x1C64) = rec[2];
        H(slot + 0x1C66) = rec[3];
        H(slot + 0x1C68) = rec[4];
    }
    W(obj + 0x2568) = (uint32_t)(obj + 0x1C5C);
    H(obj + 0x255C) = 0x1E;
    F(obj + 0x2564) = F(0x800F0CE8u);
    F(obj + 0x256C) = F(0x800F0CECu);
    H(obj + 0x2574) = 0;
    H(obj + 0x2560) = 0;
    W(obj + 0x2570) = 0;
    H(obj + 0x255E) = 0xA;

    static const uint16_t text_off[6] = {0x2E84, 0x2EDC, 0x2F08, 0x2EB0, 0x2F34, 0x2F60};
    for (int k = 0; k < 6; k++) {
        uint8_t *t = obj + text_off[k];
        func_800101B8(t, MGR + 0x90);
        func_800100CC(t, (const char *)(0x800F0CA4u + k * 8));
        W(t + 0x28) = W(obj + 0x924);
    }
}
