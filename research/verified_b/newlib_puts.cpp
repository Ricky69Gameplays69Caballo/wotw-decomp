// newlib stdio/puts.c: _puts_r (0x800C8434). Writes the string and a newline ("\n" at 0x800F9E9C) to the reent's
// stdout with one __sfvwrite (0x800C967C) of a two-element uio; returns '\n' (10) or EOF.
#include <stdint.h>

extern "C" {
uint32_t func_80082B58(const char *s);                          // strlen
int func_800C967C(void *fp, void *uio);                         // __sfvwrite

int func_800C8434(uint8_t *reent, const char *s) {
    struct {
        struct { void *iov; int iovcnt; uint32_t resid; uint32_t pad; } uio;
        struct { const char *base; uint32_t len; } iov[2];
    } f;                                                        // uio then its iovecs, as in the original frame
    uint32_t len = func_80082B58(s);
    f.iov[0].base = s;
    f.iov[0].len = len;
    f.iov[1].base = (const char *)0x800F9E9Cu;
    f.iov[1].len = 1;
    f.uio.resid = len + 1;
    f.uio.iov = f.iov;
    f.uio.iovcnt = 2;
    return func_800C967C(*(void **)(reent + 8), &f.uio) == 0 ? '\n' : -1;
}
}
