// sce* file shim over the DVD API (0x800C7444..0x800C7750): a 16-entry table at 0x80209320 of { in use, DVDFileInfo copy,
// position }. Only read-only opens are supported.
#include <stdint.h>
extern "C" {

void func_8008A9B4(const char *fmt, ...);             // OSReport-style warning
int32_t func_80092A28(const char *path);              // DVDConvertPathToEntrynum
int func_80092D1C(int32_t entry, void *fi);           // DVDFastOpen
int func_80092E58(void *fi);                          // DVDClose
int32_t func_800C733C(uint8_t *f, uint32_t n, void *buf);   // read at current position

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define FILES ((uint8_t *)0x80209320u)

int32_t sceOpen(const char *path, int flags, ...) {
    uint32_t fi[0x10];
    int i;

    if (!(flags & 1)) {
        func_8008A9B4((const char *)0x800F9D58u, path);
        return -1;
    }
    {
        int32_t entry = func_80092A28(path);
        if (entry == -1) {
            func_8008A9B4((const char *)0x800F9D9Cu, path);
            return -1;
        }
        if (!func_80092D1C(entry, fi)) {
            func_8008A9B4((const char *)0x800F9DBCu, path);
            return -1;
        }
    }
    for (i = 0; i < 16; i++) {
        uint8_t *e = FILES + i * 0x44;
        if (W(e, 0) == 0) {
            int k;
            for (k = 0; k < 15; k++) W(e, 4 + k * 4) = fi[k];
            W(e, 0) = 1;
            W(e, 0x40) = 0;
            return i;
        }
    }
    func_8008A9B4((const char *)0x800F9D18u);
    return -1;
}

int sceClose(int32_t fd) {
    uint8_t *e = FILES + fd * 0x44;
    if (W(e, 0)) {
        func_80092E58(e + 4);
        W(e, 0x40) = 0;
        W(e, 0) = 0;
    } else {
        func_8008A9B4((const char *)0x800F9CE0u);
    }
    return 1;
}

int32_t sceRead(int32_t fd, void *buf, uint32_t n) {
    uint8_t *e = FILES + fd * 0x44;
    if (e) return func_800C733C(e, n, buf);
    func_8008A9B4((const char *)0x800F9DE4u);
    return -1;
}

int32_t sceLseek(int32_t fd, int32_t off, int whence) {
    uint8_t *e;
    if (fd < 0) {
        func_8008A9B4((const char *)0x800F9E28u);
        return 0;
    }
    e = FILES + fd * 0x44;
    if (!e) {
        func_8008A9B4((const char *)0x800F9E4Cu);
        return -1;
    }
    switch (whence) {
    case 0:
        W(e, 0x40) = off;
        break;
    case 1:
        W(e, 0x40) = W(e, 0x40) + off;
        break;
    case 2:
        W(e, 0x40) = W(e, 0x38) - off;
        break;
    }
    return W(e, 0x40);
}
}
