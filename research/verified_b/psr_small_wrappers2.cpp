// More small wrappers around 0x800C4F84..0x800C6FF0: the packed colour / volume record forwards (0x800CCF84), the
// count of busy slots in the 64-word table 0x80208D1C (under the interrupt guard), the quadrant classifier of a
// point's x / z against the boundary constant, the backwards scan of a 32 KB double buffer for its last used 8-byte
// record, and the heap-0 alloc / free wrappers that initialise the heap on first use.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define SLOT_TABLE 0x80208D1Cu
#define VOICE_TABLE 0x80204E1Cu
#define HEAP_READY 0x80189DE8u

extern "C" {
void func_800CCF84(uint32_t handle, void *rec);
uint32_t func_800CCFF8(void);
void func_800CCFF0(uint32_t level);
void func_800C6EA4(void);
uint32_t func_800897C8(int heap, uint32_t size);
void func_800898C4(int heap, void *p);

struct Rec {
    uint16_t a, b, c;
};

void func_800C4F84(uint32_t handle, uint32_t value) {
    Rec r;
    r.a = value >> 24;
    r.c = 0;
    r.b = 0;
    func_800CCF84(handle, &r);
}

int func_800C5354(void) {
    int n = 0;
    for (int i = 0; i < 0x40; i++)
        if (W(SLOT_TABLE + i * 4) == 2)
            n++;
    return n;
}

uint32_t func_800C5384(void) {
    uint32_t level = func_800CCFF8();
    func_800CCFF0(func_800C5354());
    return level;
}

int func_800C603C(float *p) {
    float k = F(0x800F9A94u);
    if (p[0] >= k && p[2] >= k)
        return 1;
    float x = p[0];
    if (x < k && p[2] > k)
        return 2;
    if (x < k && p[2] < k)
        return 3;
    return 4;
}

void func_800C6C5C(uint32_t *obj, uint32_t value) {
    Rec r;
    r.a = value >> 24;
    r.c = 0;
    r.b = 0;
    uint32_t v = obj[0];
    if (v == 0)
        return;
    uint32_t h = W(VOICE_TABLE + 4 + W(v) * 0x98);
    if (h != 0)
        func_800CCF84(h, &r);
}

uint32_t func_800C6E38(uint8_t *obj) {
    uint32_t base = (uint32_t)obj + 0x54, sel = (W((uint32_t)obj + 0x64) == 0) * 4;
    uint32_t start = W(base + sel), p = start + 0x7FF8;
    for (;;) {
        if (B(p) != 0 && B(p + 1) != 0)
            return p - W(base + sel) + 8;
        p -= 8;
        if (p <= start)
            return base;
    }
}

uint32_t func_800C6F38(uint32_t size) {
    if (W(HEAP_READY) == 0)
        func_800C6EA4();
    return func_800897C8(0, size);
}

uint32_t func_800C6F80(uint32_t size) {
    if (W(HEAP_READY) == 0)
        func_800C6EA4();
    return func_800897C8(0, size);
}

void func_800C6FF0(void *p) {
    func_800898C4(0, p);
}
}
