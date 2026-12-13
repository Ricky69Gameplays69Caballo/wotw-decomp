// Sound bank file setup (0x800C23C8, func_800C23C8): derives the bank's sample file name (extension replaced by "gck"),
// registers the bank in the 32-entry open-file table with its DVD entry number, then loads the sample directory and starts
// streaming the sample data into ARAM.
#include <stdint.h>
extern "C" {

void func_800C03A8(const char *fmt, ...);                 // trace
char *func_80082AD4(char *dst, const char *src);          // strcpy
void func_800C2EE8(char *src, char *dst, uint32_t n);     // map path to disc layout
uint32_t func_80082B58(const char *s);                    // strlen
int32_t func_80092A28(const char *path);                  // DVDConvertPathToEntrynum
int func_800C2DE8(uint32_t size, void *dir);              // allocate ARAM for the samples
void func_8008254C(const char *fmt, ...);                 // OSReport
void func_800C0460(const char *fmt, ...);                 // trace
uint32_t func_800C2808(const char *name, uint32_t aram, uint32_t size, uint32_t a, uint32_t b, uint32_t c);   // start sample load

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (0x802613A0u - (off))
#define gBankFiles ((uint8_t *)0x80204A60u)

uint8_t *func_800C23C8(uint8_t *bank, const char *path, uint32_t a, uint32_t b, uint32_t c) {
    char name[0x100];
    char tmp[0x100];
    uint32_t i;
    uint8_t *s;

    if (!W(SDA(0x7C70), 0)) return 0;
    func_800C03A8((const char *)0x800F9410u);
    W(bank, 0x38) = W(bank, 4) + (uint32_t)bank;
    func_80082AD4(name, path);
    func_80082AD4(tmp, path);
    func_800C2EE8(tmp, name, 0x100);
    i = func_80082B58(name);
    while (name[i] != '.') i--;
    i++;
    name[i] = 'g';
    name[i + 1] = 'c';
    name[i + 2] = 'k';
    name[i + 3] = 0;
    for (s = gBankFiles; s <= gBankFiles + 0xF8; s += 8) {
        if (W(s, 0) == 0) {
            W(s, 0) = (uint32_t)bank;
            W(s, 4) = func_80092A28(name);
            if ((int32_t)W(s, 4) == -1) func_800C03A8((const char *)0x800F942Cu, name);
            break;
        }
    }
    if (W(bank, 0x24) == 0) {
        W(SDA(0x7C20), 0) = 1;
        return bank;
    }
    if (!func_800C2DE8(W(bank, 0x24), bank + 0x2C)) {
        func_8008254C((const char *)0x800F944Cu, W(bank, 0x24));
        return 0;
    }
    W(SDA(0x75F8), 0) += W(bank, 0x24);
    func_800C0460((const char *)0x800F947Cu, W(bank, 0x30));
    W(bank, 4) = func_800C2808(name, W(bank, 0x30), W(bank, 0x24), a, b, c);
    return bank;
}
}
