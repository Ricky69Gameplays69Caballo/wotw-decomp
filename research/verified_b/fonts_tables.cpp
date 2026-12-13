// Font glyph tables (0x8000A85C, func_8000A85C). Builds the two bitmap fonts of the fonts object: the main font has
// 124 glyphs described by 5-byte records at 0x800FC5F8 (character, then u, v, width, height), the small font 50 glyphs
// from 0x800FC864. Each glyph slot is 0x10 bytes (texture source MGR+0x60, font height, the four record values); the
// 256-byte character maps (+0x112C, +0x1A48) give the slot of each character, lower-case letters sharing the slot of
// their upper-case form in the main font. The original stores the font height into the first slot on every iteration
// (the slot base register is never advanced), which is kept. Six text objects follow, each bound to a name at
// 0x800F0CA4 .. 0x800F0CCC.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)

extern "C" {
void *func_80082874(void *p, int c, uint32_t n);                 // memset
uint16_t func_800B6C24(uint32_t textures, const char *name);     // texture height by name
void func_800101B8(uint8_t *text, uint32_t textures);            // text object init
void func_800100CC(uint8_t *text, const char *name);             // text object bind
}

extern "C" void func_8000A85C(uint8_t *obj) {
    uint8_t *map = obj + 0x112C;
    func_80082874(map, 0xFF, 0x100);
    uint16_t height = func_800B6C24(MGR + 0x60, (const char *)0x800F0C9Cu);
    const uint8_t *rec = (const uint8_t *)0x800FC5F8u;
    for (int i = 0; i < 0x7C; i++, rec += 5) {
        uint8_t *slot = obj + i * 0x10;
        map[rec[0]] = i;
        uint32_t c = rec[0];
        if (B(0x800F6CA1u + c) & 2)     // lower case
            c -= 0x20;
        map[c] = i;
        W(slot + 0x92C) = MGR + 0x60;
        H(obj + 0x930) = height;
        H(slot + 0x932) = rec[1];
        H(slot + 0x934) = rec[2];
        H(slot + 0x936) = rec[3];
        H(slot + 0x938) = rec[4];
    }
    H(obj + 0x122C) = 0x1E;
    H(obj + 0x122E) = 0xA;
    H(obj + 0x1230) = 0;
    H(obj + 0xC) = 0;
    W(obj + 0x1240) = 0;
    H(obj + 0x1244) = 0;
    W(obj + 8) = 0;
    F(obj + 0x1234) = F(0x800F0CD4u);
    F(obj + 0x123C) = F(0x800F0CD8u);
    W(obj + 0) = (uint32_t)(obj + 0x92C);
    F(obj + 4) = F(0x800F0CDCu);
    W(obj + 0x1238) = (uint32_t)(obj + 0x92C);

    map = obj + 0x1A48;
    func_80082874(map, 0xFF, 0x100);
    rec = (const uint8_t *)0x800FC864u;
    for (int i = 0; i < 0x32; i++, rec += 5) {
        uint8_t *slot = obj + i * 0x10;
        map[rec[0]] = i;
        W(obj + 0x1248 + i * 0x10) = MGR + 0x60;
        H(obj + 0x124C) = height;
        H(slot + 0x124E) = rec[1];
        H(slot + 0x1250) = rec[2];
        H(slot + 0x1252) = rec[3];
        H(slot + 0x1254) = rec[4];
    }
    H(obj + 0x1B4A) = 0xA;
    F(obj + 0x1B50) = F(0x800F0CD4u);
    H(obj + 0x1B4C) = 0;
    H(obj + 0x1B48) = 0x11;

    static const uint16_t text_off[6] = {0x1B54, 0x1BAC, 0x1BD8, 0x1B80, 0x1C04, 0x1C30};
    for (int k = 0; k < 6; k++) {
        uint8_t *t = obj + text_off[k];
        func_800101B8(t, MGR + 0x60);
        func_800100CC(t, (const char *)(0x800F0CA4u + k * 8));
        W(t + 0x28) = W(obj + 0x1240);
    }
}
