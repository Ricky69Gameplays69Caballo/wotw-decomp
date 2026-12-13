// Dolphin SDK dvdfs.c (0x80092E7C..0x800932AC): entryToPath (recursive "/parent/name" builder bounded by maxlen),
// DVDGetCurrentDir, DVDReadAsyncPrio (checks the offset / length against the file, then a prioritised absolute
// read through cbForReadAsync), cbForReadAsync, DVDPrepareStreamAsync (32 KB-aligned start and length checks, then
// DVDPrepareStreamAbsAsync), its callback forwarder and an empty helper at 0x800932AC.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define FstStart SDA(0x78FC)
#define FstStringStart SDA(0x78F8)
#define currentDirectory SDA(0x78F0)
#define ENT(i, f) (*(volatile uint32_t *)(FstStart + (i) * 12 + (f)))
#define FL(p, off) (*(volatile uint32_t *)((uint32_t)(p) + (off)))

extern "C" {
void func_8008AA34(uint32_t file, int line, uint32_t fmt, ...);   // OSPanic
int func_80094E98(void *file, uint32_t addr, uint32_t len, uint32_t off, uint32_t cb, int prio);   // DVDReadAbsAsyncPrio
int func_80095118(void *file, uint32_t len, uint32_t off, uint32_t cb);                          // DVDPrepareStreamAbsAsync

static inline uint32_t append(char *buf, uint32_t loc, uint32_t max, const char *name) {
    buf[loc] = '/';
    loc++;
    uint32_t room = max - loc, n = room;
    char *dst = buf + loc;
    while (n != 0 && *name != 0) {
        *dst++ = *name++;
        n--;
    }
    return loc + (room - n);
}

uint32_t func_80092E7C(uint32_t entry, char *buf, uint32_t max) {   // entryToPath
    if (entry == 0)
        return 0;
    const char *name = (const char *)(FstStringStart + (ENT(entry, 0) & 0xFFFFFF));
    uint32_t parent = ENT(entry, 4);
    uint32_t loc;
    if (parent == 0) {
        loc = 0;
    } else {
        const char *pname = (const char *)(FstStringStart + (ENT(parent, 0) & 0xFFFFFF));
        loc = func_80092E7C(ENT(parent, 4), buf, max);
        if (loc != max)
            loc = append(buf, loc, max, pname);
    }
    if (loc == max)
        return loc;
    return append(buf, loc, max, name);
}

int func_80092FDC(char *buf, uint32_t max) {   // DVDGetCurrentDir
    uint32_t cur = currentDirectory;
    uint32_t loc = func_80092E7C(cur, buf, max);
    if (loc == max) {
        buf[max - 1] = 0;
        return 0;
    }
    if (ENT(cur, 0) & 0xFF000000u) {
        if (loc == max - 1) {
            buf[loc] = 0;
            return 0;
        }
        buf[loc] = '/';
        loc++;
    }
    buf[loc] = 0;
    return 1;
}

int func_800930A0(void *file, uint32_t addr, uint32_t len, int32_t offset, uint32_t cb, int prio) {   // DVDReadAsyncPrio
    if (offset < 0 || (uint32_t)offset >= FL(file, 0x34))
        func_8008AA34(0x80259560u, 0x2EA, 0x80185FB0u);
    int32_t end = offset + (int32_t)len;
    if (end < 0 || (uint32_t)end >= FL(file, 0x34) + 0x20)
        func_8008AA34(0x80259560u, 0x2F0, 0x80185FB0u);
    FL(file, 0x38) = cb;
    func_80094E98(file, addr, len, FL(file, 0x30) + offset, 0x80093160u, prio);
    return 1;
}

void func_80093160(int result, void *file) {   // cbForReadAsync
    void (*cb)(int, void *) = (void (*)(int, void *))FL(file, 0x38);
    if (cb)
        cb(result, file);
}

int func_80093190(void *file, uint32_t len, uint32_t offset, uint32_t cb) {   // DVDPrepareStreamAsync
    uint32_t start = FL(file, 0x30);
    if ((start + offset) & 0x7FFF)
        func_8008AA34(0x80259560u, 0x4A9, 0x80185EB0u + 0x1C8, start, offset);
    if (len == 0)
        len = FL(file, 0x34) - offset;
    if (len & 0x7FFF)
        func_8008AA34(0x80259560u, 0x4B3, 0x80185EB0u + 0x230, len);
    uint32_t size = FL(file, 0x34);
    if (offset >= size || offset + len > size)
        func_8008AA34(0x80259560u, 0x4BB, 0x80185EB0u + 0x288, offset, len);
    FL(file, 0x38) = cb;
    return func_80095118(file, len, FL(file, 0x30) + offset, 0x8009327Cu);
}

void func_8009327C(int result, void *file) {   // cbForPrepareStreamAsync
    void (*cb)(int, void *) = (void (*)(int, void *))FL(file, 0x38);
    if (cb)
        cb(result, file);
}

void func_800932AC(void) {}
}
