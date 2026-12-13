// Dolphin SDK dvdfs.c DVDConvertPathToEntrynum (0x80092A28): walks a path through the FST (12-byte entries: word 0
// = directory flag in the top byte | name offset, word 1 = parent / file offset, word 2 = next entry / length),
// handling "/", ".", ".." and "./"; without the long-file-name flag each component must be an 8.3 name (OSPanic
// otherwise). Names compare case-insensitively (tolower); a component followed by "/" only matches directories.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define FstStart SDA(0x78FC)
#define FstStringStart SDA(0x78F8)
#define currentDirectory SDA(0x78F0)
#define LongFileNameFlag SDA(0x78EC)
#define ENT(i, f) (*(volatile uint32_t *)(FstStart + (i) * 12 + (f)))

extern "C" {
int func_800C7CB4(int c);                                   // tolower
void func_8008AA34(uint32_t file, int line, uint32_t fmt, ...);   // OSPanic

int32_t func_80092A28(const char *path) {
    const char *p = path;
    uint32_t dir = currentDirectory;
    for (;;) {
        char c = p[0];
        if (c == 0)
            return (int32_t)dir;
        if (c == '/') {
            dir = 0;
            p++;
            continue;
        }
        if (c == '.') {
            if (p[1] == '.') {
                if ((uint8_t)p[2] == '/') {
                    dir = ENT(dir, 4);
                    p += 3;
                    continue;
                }
                if (p[2] == 0)
                    return (int32_t)ENT(dir, 4);
            } else if (p[1] == '/') {
                p += 2;
                continue;
            } else if (p[1] == 0) {
                return (int32_t)dir;
            }
        }
        const char *ptr;
        if (LongFileNameFlag == 0) {
            const char *ext = 0;
            int has_ext = 0, illegal = 0;
            for (ptr = p; *ptr != 0 && *ptr != '/'; ptr++) {
                if (*ptr == '.') {
                    if (ptr - p > 8 || has_ext == 1) {
                        illegal = 1;
                        break;
                    }
                    has_ext = 1;
                    ext = ptr + 1;
                } else if (*ptr == ' ') {
                    illegal = 1;
                }
            }
            if (has_ext == 1 && ptr - ext > 3)
                illegal = 1;
            if (illegal)
                func_8008AA34(0x80259560u, 0x17F, 0x80185EB0u, path);
        } else {
            for (ptr = p; *ptr != 0 && *ptr != '/'; ptr++)
                ;
        }
        int is_dir = *ptr != 0;
        int length = ptr - p;
        uint32_t base = dir;
        uint32_t i = dir + 1;
        for (;;) {
            if (!(i < ENT(base, 8)))
                return -1;
            uint32_t w = ENT(i, 0);
            if ((w & 0xFF000000u) != 0 || is_dir != 1) {
                const char *name = (const char *)(FstStringStart + (w & 0xFFFFFF));
                const char *q = p;
                int match;
                for (;;) {
                    if (*name == 0) {
                        match = (uint8_t)*q == '/' || *q == 0;
                        break;
                    }
                    int a = func_800C7CB4(*name++);
                    if (func_800C7CB4(*q++) != a) {
                        match = 0;
                        break;
                    }
                }
                if (match == 1)
                    break;
            }
            i = (ENT(i, 0) & 0xFF000000u) ? ENT(i, 8) : i + 1;
        }
        if (is_dir == 0)
            return (int32_t)i;
        dir = i;
        p += length + 1;
    }
}
}
