// newlib stdio internals (0x800C8504..0x800C87D8): __srefill and the default FILE cookie functions __sread, __swrite,
// __sseek, __sclose (FILE layout as in newlib_fseek.cpp; this version does not free the ungetc buffer).
#include <stdint.h>
extern "C" {

typedef int32_t (*ReadFn)(uint32_t cookie, void *buf, uint32_t n);

void func_800C7E20(uint8_t *ptr);                                     // __sinit
int func_800C7CD0(uint8_t *fp);                                       // fflush
void func_800C835C(uint8_t *fp);                                      // __smakebuf
void func_800C82DC(uint8_t *ptr, void *fn);                           // _fwalk
int32_t func_800C95CC(uint8_t *ptr, int fd, void *buf, uint32_t n);   // _read_r
int32_t func_800C9574(uint8_t *ptr, int fd, int32_t off, int whence); // _lseek_r
int32_t func_800C9624(uint8_t *ptr, int fd, const void *buf, uint32_t n);   // _write_r
int func_800C94CC(uint8_t *ptr, int fd);                              // _close_r

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define SH(p, off) (*(int16_t *)((uint8_t *)(p) + (off)))
#define _impure_ptr (*(uint8_t **)0x802594CCu)
#define lflush ((void *)0x800C84E4u)

int func_800C8504(uint8_t *fp) {                 // __srefill
    int32_t r;

    if (!W(fp, 0x5C)) W(fp, 0x5C) = (uint32_t)_impure_ptr;
    if (!W(W(fp, 0x5C), 0x38)) func_800C7E20((uint8_t *)W(fp, 0x5C));
    W(fp, 4) = 0;
    if (H(fp, 0xC) & 0x20) return -1;            // __SEOF
    if (!(H(fp, 0xC) & 4)) {                      // not __SRD
        if (!(H(fp, 0xC) & 0x10)) return -1;     // not __SRW
        if (H(fp, 0xC) & 8) {                     // __SWR
            int f = func_800C7CD0(fp);
            if (f) return -1;
            W(fp, 0x18) = f;
            W(fp, 8) = f;
            H(fp, 0xC) &= ~8;
        }
        H(fp, 0xC) |= 4;
    } else if (W(fp, 0x30)) {                     // HASUB
        W(fp, 4) = W(fp, 0x3C);
        if (W(fp, 0x3C)) {
            W(fp, 0) = W(fp, 0x38);
            return 0;
        }
    }
    if (!W(fp, 0x10)) func_800C835C(fp);
    if (H(fp, 0xC) & 3) func_800C82DC((uint8_t *)W(fp, 0x5C), lflush);
    W(fp, 0) = W(fp, 0x10);
    r = ((ReadFn)W(fp, 0x20))(W(fp, 0x1C), (void *)W(fp, 0x10), W(fp, 0x14));
    W(fp, 4) = r;
    H(fp, 0xC) &= ~0x2000;                        // __SMOD
    if (r > 0) return 0;
    if (r == 0) {
        H(fp, 0xC) |= 0x20;                       // __SEOF
    } else {
        H(fp, 0xC) |= 0x40;                       // __SERR
        W(fp, 4) = 0;
    }
    return -1;
}

int32_t func_800C8678(uint8_t *fp, void *buf, uint32_t n) {    // __sread
    int32_t ret = func_800C95CC((uint8_t *)W(fp, 0x5C), SH(fp, 0xE), buf, n);
    if (ret >= 0) W(fp, 0x58) += ret;
    else H(fp, 0xC) &= ~0x1000;
    return ret;
}

int32_t func_800C86DC(uint8_t *fp, const void *buf, uint32_t n) {   // __swrite
    if (H(fp, 0xC) & 0x100) func_800C9574((uint8_t *)W(fp, 0x5C), SH(fp, 0xE), 0, 2);
    H(fp, 0xC) &= ~0x1000;
    return func_800C9624((uint8_t *)W(fp, 0x5C), SH(fp, 0xE), buf, n);
}

int32_t func_800C874C(uint8_t *fp, int32_t off, int whence) {    // __sseek
    int32_t ret = func_800C9574((uint8_t *)W(fp, 0x5C), SH(fp, 0xE), off, whence);
    if (ret == -1) {
        H(fp, 0xC) &= ~0x1000;
    } else {
        W(fp, 0x58) = ret;
        H(fp, 0xC) |= 0x1000;
    }
    return ret;
}

int func_800C87B0(uint8_t *fp) {                 // __sclose
    return func_800C94CC((uint8_t *)W(fp, 0x5C), SH(fp, 0xE));
}
}
