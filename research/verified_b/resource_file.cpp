// Resource file objects (0x8000A504 .. 0x8000A858). A file object keeps its file size at +4, its buffer size
// (file + header, 32-byte aligned) at +8, a loaded flag at +0xC and the handle of its copy in the resource store
// (W(0x800FC1E0)) at +0x14. The table object at 0x8000A774 relocates 0xD1 pointers from 0x800FC2B0.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define STORE W(0x800FC1E0u)

extern "C" {
uint32_t func_80009F98(uint8_t *obj);                                      // header size
int func_800C7444(const char *path, int mode, ...);                        // open
int func_800C76A0(int fd, int off, int whence);                            // lseek
int func_800C7648(int fd, void *buf, int len);                             // read
int func_800C75D8(int fd);                                                 // close
uint32_t func_8000898C(uint32_t store, uint32_t size);                     // reserve
uint8_t *func_8000F468(uint32_t size, int align);                          // temporary allocation (top)
uint8_t *func_8000F3B8(uint32_t size, int align);                          // temporary allocation (bottom)
void func_8000F4B4(void);                                                  // free temporaries
void func_80009FAC(uint8_t *obj, uint8_t *buf);                            // build header
void func_80008834(uint32_t store, uint32_t handle, uint8_t *buf, uint32_t size);   // store
void func_800088E0(uint32_t store, uint32_t handle, uint8_t *buf, uint32_t size);   // fetch
int func_8000A00C(uint8_t *obj, uint8_t *buf);                             // check header
void *func_800C6F38(uint32_t size);                                        // operator new
void func_80009F44(uint8_t *obj);                                          // base constructor
void func_800C6FC8(void *p);                                               // operator delete
void func_80008808(uint32_t store);
void func_8000A154(uint8_t *obj);
int func_8000A09C(uint8_t *obj);
}

static inline uint32_t buffer_size(uint8_t *obj) {
    uint32_t n = W(obj + 4) + func_80009F98(obj);
    uint32_t r = n & 0x1F;
    if (r != 0)
        n = n + 0x20 - r;
    return n;
}

extern "C" uint32_t func_8000A504(uint8_t *obj) {
    return buffer_size(obj);
}

// Load a whole file through a temporary buffer into the resource store.
extern "C" void func_8000A548(uint8_t *obj, const char *path) {
    int fd = func_800C7444(path, 1);
    if (fd < 0)
        return;
    W(obj + 4) = func_800C76A0(fd, 0, 2);
    uint32_t size = func_8000A504(obj);
    W(obj + 0xC) = 1;
    W(obj + 8) = size;
    W(obj + 0x14) = func_8000898C(STORE, size);
    uint8_t *buf = func_8000F468(W(obj + 8), 0x20);
    func_800C76A0(fd, 0, 0);
    func_800C7648(fd, buf, W(obj + 4));
    func_800C75D8(fd);
    func_80009FAC(obj, buf);
    func_80008834(STORE, W(obj + 0x14), buf, W(obj + 8));
    func_8000F4B4();
}

// Fetch the stored copy into a new temporary buffer; 0 when not loaded or the header check fails.
extern "C" uint8_t *func_8000A624(uint8_t *obj, int top) {
    uint8_t *buf = 0;
    if (W(obj + 0xC) != 0) {
        if (top != 0)
            buf = func_8000F468(W(obj + 8), 0x20);
        else
            buf = func_8000F3B8(W(obj + 8), 0x20);
        func_800088E0(STORE, W(obj + 0x14), buf, W(obj + 8));
        if (func_8000A00C(obj, buf) == 0)
            buf = 0;
    }
    return buf;
}

// Fetch the stored copy into the caller's buffer; returns the file size, or 0.
extern "C" uint32_t func_8000A6B8(uint8_t *obj, uint8_t *buf) {
    uint32_t r = 0;
    if (W(obj + 0xC) != 0) {
        func_800088E0(STORE, W(obj + 0x14), buf, W(obj + 8));
        if (func_8000A00C(obj, buf) != 0)
            r = W(obj + 4);
    }
    return r;
}

extern "C" uint8_t *func_8000A728(void) {
    uint8_t *p = (uint8_t *)func_800C6F38(0x18);
    func_80009F44(p);
    W(p + 0x14) = 0;
    W(p + 0x10) = 0x801908F8u;      // vtable
    return p;
}

extern "C" void func_8000A774(uint8_t *obj) {
    B(obj + 1) = 0xD1;
    func_80008808(STORE);
    func_8000A154(obj);
    for (uint8_t i = 0; i < B(obj + 1); i++)
        W(W(W(obj + 4) + i * 4)) = W(0x800FC2B0u + i * 4);
}

extern "C" void func_8000A7F8(uint8_t *obj, int flags) {
    W(obj + 0x10) = 0x80190890u;    // base vtable
    if (flags & 1)
        func_800C6FC8(obj);
}

extern "C" int func_8000A82C(uint8_t *obj) {
    W(obj + 8) = 0x801908C8u;
    return func_8000A09C(obj);
}
