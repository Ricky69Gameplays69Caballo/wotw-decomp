// Small runtime wrappers around 0x800C7018..0x800CEBF8: the third heap-0 allocator pair and the hook installer that
// publishes it (0x80259870 / 0x80259874), the DSP pause / resume switch on the 0xFFFF id, the in-place word byte
// swap, fputs to stdout, a destructor that resets the vtable and optionally frees, the audio subsystem init chain and
// the voice parameter setters (0x80243580 records of 0x60 bytes: +0x10 value, +0x14 / +0x18 volumes clamped to 0..127,
// dirty bit 0x40000000 in +4).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SDA(x) W(0x802613A0u - (x))
#define HEAP_READY 0x80189DE8u
#define VOICES 0x80243580u

extern "C" {
void func_800C6EA4(void);
uint32_t func_800897C8(int heap, uint32_t size);
void func_800898C4(int heap, void *p);
void func_800D3F30(uint32_t a);
void func_800D1C48(uint32_t a);
void func_800D1C8C(uint32_t a, int b);
void func_800D3F74(uint32_t a, int b);
int func_80083524(uint32_t stream, uint32_t a, uint32_t b);
void func_800C6FC8(void *p);
void func_800CA200(void);
void func_800CCA60(void);
void func_800CBDB0(void);
void func_800CA694(void);
void func_800CB15C(void);
void func_800CB8E4(void);
void func_800CDAD4(uint32_t voice);

uint32_t func_800C7018(uint32_t size) {
    if (W(HEAP_READY) == 0)
        func_800C6EA4();
    return func_800897C8(0, size);
}

void func_800C7060(void *p) {
    func_800898C4(0, p);
}

uint32_t func_800C7088(uint32_t size) {
    if (W(HEAP_READY) == 0)
        func_800C6EA4();
    return func_800897C8(0, size);
}

void func_800C70D0(void) {
    W(0x80259870u) = 0x800C7018u;
    W(0x80259874u) = 0x800C7060u;
    func_800C6EA4();
}

void func_800C7110(int resume, int id) {
    if (id != 0xFFFF)
        return;
    if (resume != 0) {
        func_800D3F30(0x8020930Cu);
        func_800D1C48(0x8020930Du);
    } else {
        func_800D1C8C(0x8020930Du, 2);
        func_800D3F74(0x8020930Cu, 2);
    }
}

void func_800C7214(uint32_t *words, int n) {
    for (int i = 0; i < n; i++)
        words[i] = __builtin_bswap32(words[i]);
}

int func_800C87D8(uint32_t a, uint32_t b) {
    return func_80083524(W(SDA(0x7ED4) + 8), a, b);
}

void *func_800C9BA4(void *obj, uint32_t flags) {
    W((uint32_t)obj + 4) = 0x80191BF8u;
    if (flags & 1)
        func_800C6FC8(obj);
    return obj;
}

void func_800CA08C(void) {
    func_800CA200();
    func_800CCA60();
    func_800CBDB0();
    func_800CA694();
    func_800CB15C();
    func_800CB8E4();
}

void func_800CEB58(uint8_t *obj, uint32_t value) {
    if (SDA(0x7500) == 3)
        return;
    uint32_t v = VOICES + W((uint32_t)obj + 0x18) * 0x60;
    W(v + 0x10) = value;
    W(v + 4) |= 0x40000000u;
}

static inline int clamp127(int x) {
    return x < 0 ? 0 : (x > 0x7F ? 0x7F : x);
}

void func_800CEB8C(uint8_t *obj, int volume) {
    uint32_t v = VOICES + W((uint32_t)obj + 0x18) * 0x60;
    W(v + 0x14) = clamp127(volume);
    func_800CDAD4(v);
    W(v + 4) |= 0x40000000u;
}

void func_800CEBF8(uint8_t *obj, int volume) {
    uint32_t v = VOICES + W((uint32_t)obj + 0x18) * 0x60;
    W(v + 0x18) = clamp127(volume);
    func_800CDAD4(v);
    W(v + 4) |= 0x40000000u;
}
}
