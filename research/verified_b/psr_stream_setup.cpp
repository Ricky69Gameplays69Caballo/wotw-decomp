// Streamed-audio buffer setup around 0x800C60C0..0x800C6EA4: carving the stream record (0x8020921C) out of the
// sound heap (two 32 KB halves of each double buffer, a transfer buffer and a 64 KB work area), opening a stream file
// into the single slot, starting the next half-buffer DMA read, the two-voice volume forward and the one-time OS
// heap initialisation behind the allocator wrappers.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SDA(x) W(0x802613A0u - (x))
#define VOICE_TABLE 0x80204E1Cu
#define HEAP_READY 0x80189DE8u
#define STREAM 0x8020921Cu

extern "C" {
void func_800C0460(const char *fmt, ...);                       // debug print
void func_800C03A8(const char *fmt, ...);                       // debug warning
int func_80092D1C(const char *name, uint32_t file);             // DVDOpen
void *func_80082874(void *p, int c, uint32_t n);                // memset
void func_800CCF84(uint32_t handle, void *rec);
void func_80089D20(uint32_t p, uint32_t n);                     // DCInvalidateRange
int func_800C0DE8(uint32_t addr, uint32_t len);
int func_800C0D88(void);
void func_8009B594(uint32_t req, int a, int b, int c, uint32_t dst, uint32_t src, uint32_t len, uint32_t cb);
void func_80088788(void);
void func_800975E8(void);
void func_80099AD4(void);
void func_800932B0(void);
uint32_t func_80089A34(void);
uint32_t func_80089A2C(void);
uint32_t func_80089950(uint32_t lo, uint32_t hi, int heaps);
void func_80089A44(uint32_t lo);
int func_800899C0(uint32_t lo, uint32_t hi);
void func_80089940(int heap);

struct Rec {
    uint16_t a, b, c;
};

void func_800C60C0(uint32_t size) {
    uint32_t base = SDA(0x7C6C), top = SDA(0x7C68) + (size - 0x20000);
    func_800C0460((const char *)0x800F9A98u, base);
    base += 0x10000;
    func_800C0460((const char *)0x800F9AB0u, SDA(0x7C68));
    uint32_t s = STREAM;
    W(s + 0x5C) = top;
    W(s + 0x54) = base;
    W(s + 0x58) = base + 0x8000;
    W(s + 0x9C) = base + 0x10000;
    W(s + 0x60) = top + 0x8000;
    static const uint8_t zero[] = {0x48, 0x44, 0x4C, 0x50, 0x64, 0x04, 0x68, 0x6C, 0x70, 0x74, 0x78, 0x7C, 0x80, 0x8C,
                                   0x00, 0x98, 0x90, 0xA0, 0xA4, 0xE4, 0xEC, 0x84, 0x88};
    for (unsigned i = 0; i < sizeof(zero); i++)
        W(s + zero[i]) = 0;
    func_800C0460((const char *)0x800F9AC8u, W(s + 0x5C));
    func_800C0460((const char *)0x800F9AE8u, W(s + 0x60));
}

int func_800C6274(const char *name, uint32_t a, uint32_t b) {
    int slot = -1;
    if (W(0x80209220u) == 0) {
        slot = 0;
        W(0x80209220u) = 1;
        W(0x802092A0u) = 0;
        W(0x80209300u) = 0;
    }
    if (slot == -1) {
        func_800C03A8((const char *)0x800F9B0Cu);
        return -1;
    }
    uint32_t r = 0x80209224u + slot * 0xF0;
    if (func_80092D1C(name, r) != 0) {
        func_800C0460((const char *)0x800F9B50u, name);
        uint32_t len = W(r + 0x34);
        if (len == 0) {
            func_800C03A8((const char *)0x800F9B74u);
            return -1;
        }
        uint32_t buf = W(r + 0x4C);
        W(r + 0x68) = (len + 0x1F) & ~0x1Fu;
        W(r + 0x70) = a;
        W(r + 0x74) = b;
        W(r + 0x80) = 0;
        func_80082874((void *)buf, 0, 0x10000);
        if (func_80092D1C(name, r + 0xA0) != 0) {
            func_800C03A8((const char *)0x800F9B50u, name);
            return slot;
        }
    }
    func_800C03A8((const char *)0x800F9B30u, name);
    return -1;
}

void func_800C6CC0(uint32_t *obj, uint32_t left, uint32_t right) {
    if (obj[0] == 0)
        return;
    Rec r;
    r.a = left >> 24;
    r.b = 0;
    r.c = 0;
    uint32_t h = W(VOICE_TABLE + 4 + W(obj[0]) * 0x98);
    if (h != 0)
        func_800CCF84(h, &r);
    uint32_t v = obj[0];
    r.a = right >> 24;
    r.c = 0;
    r.b = 0;
    h = W(VOICE_TABLE + 4 + W(v + 4) * 0x98);
    if (h != 0)
        func_800CCF84(h, &r);
}

void func_800C6D64(void) {
}

void func_800C6D68(uint8_t *self) {
    uint32_t s = (uint32_t)self, pos = W(s + 0x94), len = 0x8000 - pos;
    int second = W(s + 0x64) == 0;
    W(s + 0x68) = len;
    if (W(s + 0x90) != 0) {
        func_800C03A8((const char *)0x800F9C48u);
        return;
    }
    uint32_t src = (second ? W(s + 0x60) : W(s + 0x5C)) + pos, dst = W(s + 0x9C);
    func_80089D20(dst, len);
    func_800C0DE8(dst, len);
    int n = func_800C0D88();
    func_8009B594(0x80204534u + n * 32, 0, 0, 1, dst, src, len, 0x800C68C8u);
}

void func_800C6EA4(void) {
    if (W(HEAP_READY) != 0)
        return;
    func_80088788();
    func_800975E8();
    func_80099AD4();
    func_800932B0();
    uint32_t lo = func_80089A34();
    uint32_t hi = func_80089A2C();
    lo = func_80089950(lo, hi, 1);
    hi &= ~0x1Fu;
    func_80089A44(lo);
    func_80089940(func_800899C0((lo + 0x1F) & ~0x1Fu, hi));
    func_80089A44(hi);
    W(HEAP_READY) = 1;
}
}
