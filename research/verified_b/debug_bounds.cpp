// Debug bounds wireframe (0x800BC68C, func_800BC68C): draws the entry's object bounding box (min/max at object +0x00/+0x10)
// in model space as 12 GX lines of one colour.
#include <stdint.h>
extern "C" {

void func_800AA2E4(uint32_t type, void *color, float a, float b, float c, float d);   // GXSetFog
void func_800A6FD4(uint32_t n);
void func_800A558C(uint32_t n);
void func_800A8A48(uint32_t n);
void func_800AA6D8(uint32_t a, uint32_t b, uint32_t c);
void func_800AA680(uint32_t enable);
void func_800AA6AC(uint32_t enable);
void func_800A8388(uint32_t a, uint32_t b);
void func_800A7010(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g);
void func_800AA62C(uint32_t a, uint32_t b, uint32_t c, uint32_t d);
void func_800A5F94(uint32_t mode);
void func_800A4A40(void);
void func_800A4424(void *desc);
void func_800B8D34(const float *m);
void func_800B3FCC(void *tex);
void func_800A5D74(uint32_t prim, uint32_t fmt, uint32_t n);

#define FIFO_F (*(volatile float *)0xCC008000u)
#define FIFO_B (*(volatile uint8_t *)0xCC008000u)

// corner selection per vertex: x (0 = min, 1 = max), y, z
static const uint8_t kEdges[24][3] = {
    {0, 0, 0}, {0, 0, 1}, {0, 0, 0}, {1, 0, 0}, {1, 0, 0}, {1, 0, 1}, {0, 0, 1}, {1, 0, 1},
    {0, 0, 0}, {0, 1, 0}, {0, 0, 1}, {0, 1, 1}, {1, 0, 0}, {1, 1, 0}, {1, 0, 1}, {1, 1, 1},
    {0, 1, 0}, {0, 1, 1}, {0, 1, 0}, {1, 1, 0}, {1, 1, 0}, {1, 1, 1}, {0, 1, 1}, {1, 1, 1},
};

void func_800BC68C(uint8_t *entry, uint32_t r, uint32_t g, uint32_t b, uint32_t a) {
    uint32_t color = (uint32_t)__builtin_return_address(0);   // (sic) the original passes the link register as fog colour
    float zero = *(float *)0x800F86CCu;
    uint32_t box[8];
    const float *bx = (const float *)box;
    const uint32_t *obj;
    int i;

    func_800AA2E4(0, &color, zero, zero, zero, zero);
    func_800A6FD4(1);
    func_800A558C(1);
    func_800A8A48(1);
    func_800AA6D8(1, 3, 1);
    func_800AA680(1);
    func_800AA6AC(0);
    func_800A8388(0, 0);
    func_800A7010(4, 0, 1, 1, 0, 0, 2);
    func_800AA62C(1, 4, 5, 0);
    func_800A5F94(0);
    func_800A4A40();
    func_800A4424((void *)0x80189C44u);
    func_800B8D34((const float *)(entry + 0x10));
    func_800B3FCC(0);
    obj = *(const uint32_t **)entry;
    for (i = 0; i < 8; i++) box[i] = obj[i];
    func_800A5D74(0xA8, 7, 0x18);
    for (i = 0; i < 24; i++) {
        FIFO_F = bx[kEdges[i][0] ? 4 : 0];
        FIFO_F = bx[kEdges[i][1] ? 5 : 1];
        FIFO_F = bx[kEdges[i][2] ? 6 : 2];
        FIFO_B = (uint8_t)r;
        FIFO_B = (uint8_t)g;
        FIFO_B = (uint8_t)b;
        FIFO_B = (uint8_t)a;
        FIFO_F = *(float *)0x800F86CCu;
        FIFO_F = *(float *)0x800F86CCu;
    }
}
}
