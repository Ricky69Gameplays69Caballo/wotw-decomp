// newlib fseek (0x800C7EF8, func_800C7EF8) as linked in this game: FILE fields _p +0, _r +4, _flags +0xC (u16), _file +0xE,
// _bf._base +0x10, _cookie +0x1C, _seek +0x28, _ub._base +0x30, _up +0x38, _ur +0x3C, _blksize +0x54, _offset +0x58,
// _data +0x5C. This version never frees the ungetc buffer (no FREEUB).
#include <stdint.h>
extern "C" {

typedef int32_t (*SeekFn)(uint32_t cookie, int32_t off, int whence);

void func_800C7E20(uint8_t *ptr);                        // __sinit
int func_800C7CD0(uint8_t *fp);                          // fflush
void func_800C835C(uint8_t *fp);                         // __smakebuf
int func_800C951C(uint8_t *ptr, int file, void *st);     // _fstat_r
int func_800C8504(uint8_t *fp);                          // __srefill

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define SH(p, off) (*(int16_t *)((uint8_t *)(p) + (off)))
#define _impure_ptr (*(uint8_t **)0x802594CCu)
#define __sseek ((SeekFn)0x800C874Cu)

#define __SNBF 0x0002
#define __SRD 0x0004
#define __SWR 0x0008
#define __SRW 0x0010
#define __SEOF 0x0020
#define __SAPP 0x0100
#define __SOPT 0x0400
#define __SNPT 0x0800
#define __SOFF 0x1000
#define __SMOD 0x2000

int func_800C7EF8(uint8_t *fp, int32_t offset, int whence) {
    uint8_t *ptr;
    SeekFn seekfn;
    int32_t target, curoff;
    uint32_t n;
    uint32_t st[0x10];
    int havepos;

    if (!W(fp, 0x5C)) W(fp, 0x5C) = (uint32_t)_impure_ptr;
    if (!W(W(fp, 0x5C), 0x38)) func_800C7E20((uint8_t *)W(fp, 0x5C));
    ptr = (uint8_t *)W(fp, 0x5C);
    if ((W(fp, 0xC) & 0x01080000) == 0x01080000) func_800C7CD0(fp);     // __SAPP | __SWR

    seekfn = (SeekFn)W(fp, 0x28);
    if (!seekfn) {
        W(ptr, 0) = 29;                                     // ESPIPE
        return -1;
    }
    switch (whence) {
    case 1:
        func_800C7CD0(fp);
        if (H(fp, 0xC) & __SOFF) {
            curoff = W(fp, 0x58);
        } else {
            curoff = seekfn(W(fp, 0x1C), 0, 1);
            if (curoff == -1) return -1;
        }
        if (H(fp, 0xC) & __SRD) {
            curoff -= W(fp, 4);
            if (W(fp, 0x30)) curoff -= W(fp, 0x3C);
        } else if ((H(fp, 0xC) & __SWR) && W(fp, 0)) {
            curoff += W(fp, 0) - W(fp, 0x10);
        }
        offset += curoff;
        whence = 0;
        havepos = 1;
        break;
    case 0:
    case 2:
        havepos = 0;
        break;
    default:
        W(ptr, 0) = 22;                                     // EINVAL
        return -1;
    }

    if (W(fp, 0x10) == 0) func_800C835C(fp);
    if (H(fp, 0xC) & (__SWR | __SRW | __SNBF | __SNPT)) goto dumb;
    if (!(H(fp, 0xC) & __SOPT)) {
        if (seekfn != __sseek || SH(fp, 0xE) < 0 || func_800C951C(ptr, SH(fp, 0xE), st) || (st[1] & 0xF000) != 0x8000) {
            H(fp, 0xC) |= __SNPT;
            goto dumb;
        }
        W(fp, 0x54) = 0x400;
        H(fp, 0xC) |= __SOPT;
    }

    if (whence == 0) {
        target = offset;
    } else {
        if (func_800C951C(ptr, SH(fp, 0xE), st)) goto dumb;
        target = st[4] + offset;
    }

    if (!havepos) {
        if (H(fp, 0xC) & __SOFF) {
            curoff = W(fp, 0x58);
        } else {
            curoff = seekfn(W(fp, 0x1C), 0, 1);
            if (curoff == -1) goto dumb;
        }
        curoff -= W(fp, 4);
        if (W(fp, 0x30)) curoff -= W(fp, 0x3C);
    }
    if (W(fp, 0x30)) {
        curoff += W(fp, 4);
        n = W(fp, 0x38) - W(fp, 0x10);
        curoff -= n;
        n += W(fp, 0x3C);
    } else {
        n = W(fp, 0) - W(fp, 0x10);
        curoff -= n;
        n += W(fp, 4);
    }

    if (!(H(fp, 0xC) & __SMOD) && target >= curoff && (uint32_t)target < (uint32_t)(curoff + n)) {
        int32_t o = target - curoff;
        H(fp, 0xC) &= ~__SEOF;
        W(fp, 0) = W(fp, 0x10) + o;
        W(fp, 4) = n - o;
        return 0;
    }

    curoff = target & -(int32_t)W(fp, 0x54);
    if (seekfn(W(fp, 0x1C), curoff, 0) == -1) goto dumb;
    W(fp, 4) = 0;
    H(fp, 0xC) &= ~__SEOF;
    n = target - curoff;
    if (n) {
        if (func_800C8504(fp) || W(fp, 4) < n) goto dumb;
        W(fp, 4) -= n;
        W(fp, 0) += n;
    }
    return 0;

dumb: {
        int r = func_800C7CD0(fp);
        if (r) return -1;
        if (seekfn(W(fp, 0x1C), offset, whence) == -1) return -1;
        H(fp, 0xC) &= ~__SEOF;
        W(fp, 4) = r;
        W(fp, 0) = W(fp, 0x10);
        return 0;
    }
}
}
