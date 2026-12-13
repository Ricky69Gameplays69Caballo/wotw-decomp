// CKitchenSE::Render (0x8006F68C). Draws the kitchen models (the three counters unless the event is in state 4, the
// stove, the two pans and the two serving hatches), then fades by state (+8) with the step counter (+9, 0..52):
// state 0 shows the pans and hides the hatches; states 2 and 3 cross-fade the door (+0x10, drawn here; in state 2
// it also grows from the floor) in while the pans fade out and the hatches in; state 4 draws the full-size door with
// the pans hidden and the hatches shown.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define MGR W(0x801A5B44u)
#define K(off) F(0x800F6000u + (off))
#define GEO(b) (W(MGR + 0x1E8) + (b) * 0x9C)

extern "C" {
void func_800B8B68(uint32_t scene, uint32_t geometry);
void func_800B1F58(uint32_t scene, uint32_t geometry, int alpha);
}

static inline void draw(uint32_t g) { func_800B8B68(MGR + 0x1E0, g); }
static inline void fade(uint32_t g, uint8_t a) { func_800B1F58(MGR + 0x1E0, g, a); }

extern "C" void func_8006F68C(uint8_t *self) {
    uint32_t door = GEO(B(self + 0x10));
    if (B(self + 8) != 4)
        for (uint8_t *p = self + 0x1C; p <= self + 0x24; p += 4)
            draw(W(p));
    draw(GEO(B(self + 0x18)));
    for (int i = 0; i <= 1; i++)
        draw(GEO(B(self + 0x16 + i)));
    draw(GEO(B(self + 0x11)));
    draw(GEO(B(self + 0x12)));
    uint8_t a;
    switch (B(self + 8)) {
    case 0:
        for (int i = 0; i <= 1; i++)
            fade(GEO(B(self + 0x16 + i)), 0x7F);
        fade(GEO(B(self + 0x11)), 0);
        fade(GEO(B(self + 0x12)), 0);
        return;
    case 2: {
        uint32_t v = B(self + 9);
        float s = F(W(door) + 0x2C) * (float)v / K(0x200);
        F(door + 0x44) = K(0x204);
        F(door + 0x38) = s;
        F(door + 0x10) = s;
        fade(door, (uint8_t)((int)(v * 0x7F) / 52));
        draw(door);
        a = (uint8_t)((int)(B(self + 9) * 0x7F) / 52);
        for (int i = 0; i <= 1; i++)
            fade(GEO(B(self + 0x16 + i)), (uint8_t)(0x7F - a));
        break;
    }
    case 3:
        a = (uint8_t)((int)(B(self + 9) * 0x7F) / 52);
        fade(door, a);
        draw(door);
        for (int i = 0; i <= 1; i++)
            fade(GEO(B(self + 0x16 + i)), (uint8_t)(0x7F - a));
        break;
    case 4: {
        float s = F(W(door) + 0x2C);
        F(door + 0x38) = s;
        F(door + 0x10) = s;
        draw(door);
        for (int i = 0; i <= 1; i++)
            fade(GEO(B(self + 0x16 + i)), 0);
        fade(GEO(B(self + 0x11)), 0x7F);
        fade(GEO(B(self + 0x12)), 0x7F);
        return;
    }
    default:
        return;
    }
    fade(GEO(B(self + 0x11)), a);
    fade(GEO(B(self + 0x12)), a);
}
