// GNU libstdc++ basic_filebuf<char> buffer setup at 0x800D4918..0x800D4B0C (layout as in libstdcxx_filebuf1.cpp):
// _M_allocate_buffers(buf, size) -- external buffer (caller's or malloc'd), internal buffer sized
// max(size * max(encoding, 1), max_length) from the codecvt facet; the default-size wrapper rounding the buffer size up
// to a 4 KB multiple of SDA -0x7A38; (the read-mode switch is in libstdcxx_filebuf3.cpp).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define SH(a) (*(volatile int16_t *)(uint32_t)(a))

typedef int32_t (*Fn)(uint32_t self);

extern "C" {
uint32_t func_800C7088(uint32_t n);   // malloc
void func_800D48C0(uint32_t self);    // free buffers
int func_800D4918(uint32_t self, uint32_t buf, int32_t size);

static inline int32_t cvt_call(uint32_t cvt, uint32_t slot) {
    uint32_t vt = W(cvt + 0xC);
    return ((Fn)W(vt + slot + 4))(cvt + SH(vt + slot));
}

int func_800D4A34(uint32_t self) {   // allocate default-size buffers
    uint32_t bs = SDA(0x7A38);
    return func_800D4918(self, 0, (int32_t)(((bs + 0xFFF) / bs) * bs));
}

}
