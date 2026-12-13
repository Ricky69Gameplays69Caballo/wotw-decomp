// Memory-card save header builder (0x80008454, func_80008454). Writes the CARDStat comment block into out: the game
// title (14-byte string at 0x800EED68) and the save name (ctx + 8), each space-padded to 32 bytes, then the banner /
// icon image data: 0x1800 bytes from offset 0x20 of the 0x1960-byte file named at 0x800EED88, then 0x2000 bytes from
// offset 0x11E0 and 0x200 bytes from offset 0xEC0 of the 0x31E0-byte file whose 14-byte name is at 0x800EED78.
// Returns the number of bytes written (0x40 plus each file that opened).
#include <stdint.h>

extern "C" {
char *func_80082AD4(char *dst, const char *src);       // strcpy
uint32_t func_80082B58(const char *s);                 // strlen
int func_800C7444(const char *path, int mode, ...);    // open
int func_800C7648(int fd, void *buf, int len);         // read
int func_800C75D8(int fd);                             // close
}

struct Name14 { uint32_t w[3]; uint16_t h; };

static void copy_words(uint8_t *dst, const uint8_t *src, uint32_t n) {
    for (uint32_t i = 0; i < n; i += 4)
        *(uint32_t *)(dst + i) = *(const uint32_t *)(src + i);
}

extern "C" int func_80008454(uint8_t *ctx, uint8_t *out) {
    struct {                    // mirrors the original frame (sp + 8 ...)
        Name14 title;
        uint8_t pad0[2];
        Name14 icon_file;
        uint8_t pad1[2];
        char name1[32];
        char name2[32];
        uint8_t icon[0x1960];
        uint8_t banner[0x31E0];
    } f;
    f.title = *(const Name14 *)0x800EED68u;
    f.icon_file = *(const Name14 *)0x800EED78u;
    for (int i = 0; i < 32; i++) {
        f.name1[i] = ' ';
        f.name2[i] = ' ';
    }
    func_80082AD4(f.name1, (const char *)&f.title);
    if (func_80082B58((const char *)&f.title) <= 31)
        f.name1[func_80082B58((const char *)&f.title)] = ' ';
    const char *save_name = (const char *)(ctx + 8);
    func_80082AD4(f.name2, save_name);
    if (func_80082B58(save_name) <= 31)
        f.name2[func_80082B58(save_name)] = ' ';
    copy_words(out, (const uint8_t *)f.name1, 32);
    copy_words(out + 0x20, (const uint8_t *)f.name2, 32);

    uint8_t *p = out + 0x40;
    int total = 0x40;
    int fd = func_800C7444((const char *)0x800EED88u, 1);
    if (fd >= 0) {
        func_800C7648(fd, f.icon, 0x1960);
        copy_words(p, f.icon + 0x20, 0x1800);
        p = out + 0x1840;
        total = 0x1840;
        func_800C75D8(fd);
    }
    fd = func_800C7444((const char *)&f.icon_file, 1);
    if (fd >= 0) {
        func_800C7648(fd, f.banner, 0x31E0);
        copy_words(p, f.banner + 0x11E0, 0x2000);
        copy_words(p + 0x2000, f.banner + 0xEC0, 0x200);
        total += 0x2200;
        func_800C75D8(fd);
    }
    return total;
}
