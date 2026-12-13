// newlib __sfvwrite (0x800C967C, func_800C967C): writes a __suio (iov list, count, resid) to a FILE, unbuffered in 1 KB
// chunks, fully buffered (string streams only fill what fits but report everything written), or line buffered.
#include <stdint.h>
extern "C" {

typedef int32_t (*WriteFn)(uint32_t cookie, const void *buf, uint32_t n);

int func_800C99F8(uint8_t *fp);                                   // __swsetup
void *func_800C9264(void *dst, const void *src, uint32_t n);      // memmove
int func_800C7CD0(uint8_t *fp);                                   // fflush
void *func_80086A68(const void *s, int c, uint32_t n);            // memchr

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))

#define __SNBF 0x0002
#define __SLBF 0x0001
#define __SWR 0x0008
#define __SERR 0x0040
#define __SSTR 0x0200

#define FP_P(fp) W(fp, 0)
#define FP_W(fp) W(fp, 8)
#define FP_BASE(fp) W(fp, 0x10)
#define FP_SIZE(fp) W(fp, 0x14)
#define FP_WRITE(fp) ((WriteFn)W(fp, 0x24))
#define FP_COOKIE(fp) W(fp, 0x1C)
#define COPY(n) func_800C9264((void *)FP_P(fp), p, (n))
#define GETIOV(extra)                  \
    while (len == 0) {                 \
        extra;                         \
        p = (const char *)iov[0];      \
        len = iov[1];                  \
        iov += 2;                      \
    }

int func_800C967C(uint8_t *fp, uint32_t *uio) {
    uint32_t len;
    const char *p;
    uint32_t *iov;
    int32_t w, s;
    int nlknown, nldist;

    if ((len = uio[2]) == 0) return 0;
    if ((!(H(fp, 0xC) & __SWR) || FP_BASE(fp) == 0) && func_800C99F8(fp)) return -1;

    iov = (uint32_t *)uio[0];
    len = 0;
    if (H(fp, 0xC) & __SNBF) {
        do {
            GETIOV(;);
            w = FP_WRITE(fp)(FP_COOKIE(fp), p, len > 0x400 ? 0x400 : len);
            if (w <= 0) goto err;
            p += w;
            len -= w;
        } while ((uio[2] -= w) != 0);
    } else if ((H(fp, 0xC) & __SLBF) == 0) {
        do {
            GETIOV(;);
            w = FP_W(fp);
            if (H(fp, 0xC) & __SSTR) {
                if (len < (uint32_t)w) w = len;
                COPY(w);
                FP_W(fp) -= w;
                FP_P(fp) += w;
                w = len;
            } else if (FP_P(fp) > FP_BASE(fp) && len > (uint32_t)w) {
                COPY(w);
                FP_P(fp) += w;
                if (func_800C7CD0(fp)) goto err;
            } else if (len >= (uint32_t)(w = FP_SIZE(fp))) {
                w = FP_WRITE(fp)(FP_COOKIE(fp), p, w);
                if (w <= 0) goto err;
            } else {
                w = len;
                COPY(w);
                FP_W(fp) -= w;
                FP_P(fp) += w;
            }
            p += w;
            len -= w;
        } while ((uio[2] -= w) != 0);
    } else {
        nlknown = 0;
        do {
            GETIOV(nlknown = 0);
            if (!nlknown) {
                const char *nl = (const char *)func_80086A68(p, '\n', len);
                nldist = nl ? nl + 1 - p : (int)len + 1;
                nlknown = 1;
            }
            s = (uint32_t)nldist > len ? (int32_t)len : nldist;
            w = FP_W(fp) + FP_SIZE(fp);
            if (FP_P(fp) > FP_BASE(fp) && s > w) {
                COPY(w);
                FP_P(fp) += w;
                if (func_800C7CD0(fp)) goto err;
            } else if (s >= (w = FP_SIZE(fp))) {
                w = FP_WRITE(fp)(FP_COOKIE(fp), p, w);
                if (w <= 0) goto err;
            } else {
                w = s;
                COPY(w);
                FP_W(fp) -= w;
                FP_P(fp) += w;
            }
            if ((nldist -= w) == 0) {
                if (func_800C7CD0(fp)) goto err;
                nlknown = 0;
            }
            p += w;
            len -= w;
        } while ((uio[2] -= w) != 0);
    }
    return 0;

err:
    H(fp, 0xC) |= __SERR;
    return -1;
}
}
