// GNU libstdc++ (GCC 2.95-era) 0x800D4238..0x800D4714: the translation unit's static initialisation / destruction
// (ios_base::Init object -0x74A4, a facet holder -0x74A0, the classic locale -0x7498, a node-allocated vector at
// 0x80245F40 registered under a dynamic EH cleanup frame), its global ctor / dtor thunks, and the basic_file<char>
// helpers over newlib stdio: fd-is-regular / file-size via fstat (st_mode +4, st_size +0x10), basic_file ctor
// (fd -1, mode 0, open / own flags +0xC / +0xD, default buffer size SDA -0x7A38 = 0x1000), sys_open on an fd (mode from
// O_ACCMODE bits), close, read, write-all, seek and the two trivial virtuals. basic_file: fd +0, FILE* +4,
// open-mode +8, is-open +0xC, owns-FILE +0xD, is-regular +0xE.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define SDAADDR(off) (0x802613A0u - (off))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
uint32_t func_80088140(void);                          // __get_eh_context
void func_800ADBC4(uint32_t vec, uint32_t init);       // vector initialisation under the cleanup frame
void func_800C6FC8(uint32_t p);                        // operator delete
void func_800ACF24(uint32_t p, uint32_t n);            // node allocator deallocate
uint32_t func_800D3F30(uint32_t self);                 // ios_base::Init::Init
void func_800D3F74(uint32_t self, uint32_t flags);     // ios_base::Init::~Init
void func_800E1A5C(uint32_t self);                     // facet holder ctor
void func_800E1A70(uint32_t self, uint32_t flags);     // facet holder dtor
void func_800D407C(uint32_t self, uint32_t impl);      // locale::locale(_Impl*)
void func_800D40D8(uint32_t self, uint32_t flags);     // locale::~locale
int func_800C78A8(int fd, uint8_t *st);                // fstat
int func_800E1DC4(uint32_t f);                         // fclose
uint32_t func_800E1F3C(uint32_t buf, uint32_t sz, uint32_t n, uint32_t f);   // fread
int32_t func_800E2154(uint32_t buf, uint32_t sz, int32_t n, uint32_t f);     // fwrite
int func_800C7EF8(uint32_t f, int32_t off, int whence);                     // fseek

void func_800D4238(int initialize, int priority) {   // __static_initialization_and_destruction_0
    uint32_t ctx = func_80088140();
    if (priority != 0xFFFF)
        return;
    if (initialize) {
        func_800D3F30(SDAADDR(0x74A4));
        func_800E1A5C(SDAADDR(0x74A0));
        func_800D407C(SDAADDR(0x7498), 0x80245F50u);
        volatile uint32_t scratch[2];
        volatile uint32_t frame[3];
        uint32_t chain = W(ctx + 4);
        frame[1] = 0x800AE1A4u;
        frame[0] = W(chain + 4);
        frame[2] = (uint32_t)scratch;
        W(chain + 4) = (uint32_t)frame;
        func_800ADBC4(0x80245F40u, 0x800FA3D0u);
        chain = W(ctx + 4);
        W(chain + 4) = W(W(chain + 4));
        return;
    }
    uint32_t p = W(0x80245F40u);
    uint32_t n = W(0x80245F40u + 0xC) - p;
    if (p) {
        if (n > 0x80)
            func_800C6FC8(p);
        else
            func_800ACF24(p, n);
    }
    func_800D40D8(SDAADDR(0x7498), 2);
    func_800E1A70(SDAADDR(0x74A0), 2);
    func_800D3F74(SDAADDR(0x74A4), 2);
}

int func_800D43A4(int fd) {   // fd refers to a regular file
    uint8_t st[0x44];
    int r = 0;
    if (func_800C78A8(fd, st) == 0 && (*(volatile uint32_t *)(st + 4) & 0x8000))
        r = 1;
    return r;
}

int32_t func_800D43F0(int fd) {   // size of a regular file (0 otherwise)
    uint8_t st[0x44];
    int32_t r = 0;
    if (func_800C78A8(fd, st) == 0 && (*(volatile uint32_t *)(st + 4) & 0x8000)) {
        r = *(volatile int32_t *)(st + 0x10);
        if (r < 0)
            r = 0;
    }
    return r;
}

void func_800D4448(uint32_t self) {   // basic_file<char>::basic_file
    B(self + 0xD) = 0;
    B(self + 0xC) = 0;
    W(self) = 0xFFFFFFFFu;
    W(self + 8) = 0;
    if (SDA(0x7A38) == 0)
        SDA(0x7A38) = 0x1000;
}

int32_t func_800D4478(uint32_t self) {   // basic_file<char>::showmanyc-style size query
    return func_800D43F0((int)W(self));
}

int func_800D449C(uint32_t self, int fd) {   // basic_file<char>::sys_open(fd)
    uint8_t st[0x44];
    if (B(self + 0xC) != 0 || fd < 0 || func_800C78A8(fd, st) != 0)
        return 0;
    uint32_t mode;
    switch (*(volatile uint32_t *)(st + 4) & 0x180) {
    case 0x100: mode = 8; break;
    case 0x80: mode = 0x10; break;
    case 0x180: mode = 0x18; break;
    default: return 0;
    }
    W(self + 8) = mode;
    W(self) = (uint32_t)fd;
    B(self + 0xC) = 1;
    B(self + 0xD) = 0;
    B(self + 0xE) = (uint8_t)func_800D43A4(fd);
    return 1;
}

int func_800D4560(uint32_t self) {   // basic_file<char>::close
    if (!B(self + 0xC))
        return 0;
    int r = 1;
    if (B(self + 0xD))
        r = func_800E1DC4(W(self + 4)) == 0;
    W(self + 8) = 0;
    B(self + 0xC) = 0;
    B(self + 0xD) = 0;
    return r;
}

uint32_t func_800D45D0(uint32_t self, uint32_t buf, uint32_t n) {   // basic_file<char>::xsgetn
    return func_800E1F3C(buf, 1, n, W(self + 4));
}

int func_800D45FC(uint32_t self, uint32_t buf, int32_t n) {   // basic_file<char>::xsputn (all or nothing)
    for (;;) {
        int32_t w = func_800E2154(buf, 1, n, W(self + 4));
        if (n == w)
            return 1;
        if (w <= 0 || w >= n)
            return 0;
        buf += w;
        n -= w;
    }
}

int func_800D4670(uint32_t self, int32_t off, int dir) {   // basic_file<char>::seekoff
    int whence;
    switch (dir) {
    case 1:
        if (off < 0)
            return -1;
        whence = 0;
        break;
    case 2:
        whence = 1;
        break;
    case 4:
        if (-off > func_800D4478(self))
            return -1;
        whence = 2;
        break;
    default:
        return -1;
    }
    return func_800C7EF8(W(self + 4), off, whence);
}

int func_800D4708(void) {
    return 0;
}

void func_800D4710(void) {
}
}
