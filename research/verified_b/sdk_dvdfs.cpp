// Dolphin SDK dvdfs.c (0x800929F0..0x80092E78): __DVDFSInit (FST location from the boot info at 0x80000038, entry
// count from the root entry, string table right after the entries), DVDFastOpen (entry number -> file info: start
// +0x30, length +0x34, callback +0x38 cleared, command state +0xC cleared; directories and bad numbers fail), DVDOpen
// (path lookup, reports "file not found" with the current directory) and DVDClose (cancels the file's command).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define BootInfo SDA(0x7900)
#define FstStart SDA(0x78FC)
#define FstStringStart SDA(0x78F8)
#define MaxEntryNum SDA(0x78F4)
#define ENT(i, f) (*(volatile uint32_t *)(FstStart + (i) * 12 + (f)))
#define F(p, off) (*(volatile uint32_t *)((uint32_t)(p) + (off)))

extern "C" {
int32_t func_80092A28(const char *path);                   // DVDConvertPathToEntrynum
int func_80092FDC(char *buf, uint32_t max);                 // DVDGetCurrentDir
void func_8008A9B4(uint32_t fmt, ...);                      // OSReport
int func_8009583C(void *block);                             // DVDCancel

void func_800929F0(void) {   // __DVDFSInit
    BootInfo = 0x80000000u;
    FstStart = *(volatile uint32_t *)0x80000038u;
    if (FstStart == 0)
        return;
    MaxEntryNum = ENT(0, 8);
    FstStringStart = FstStart + MaxEntryNum * 12;
}

static inline int fill(int32_t entry, void *file) {
    if (ENT(entry, 0) & 0xFF000000u)
        return 0;
    F(file, 0x30) = ENT(entry, 4);
    F(file, 0x34) = ENT(entry, 8);
    F(file, 0x38) = 0;
    F(file, 0xC) = 0;
    return 1;
}

int func_80092D1C(int32_t entry, void *file) {   // DVDFastOpen
    if (entry < 0 || (uint32_t)entry >= MaxEntryNum)
        return 0;
    return fill(entry, file);
}

int func_80092D90(const char *path, void *file) {   // DVDOpen
    char dir[0x80];
    int32_t entry = func_80092A28(path);
    if (entry < 0) {
        func_80092FDC(dir, 0x80);
        func_8008A9B4(0x80185F78u, path, dir);
        return 0;
    }
    return fill(entry, file);
}

int func_80092E58(void *file) {   // DVDClose
    func_8009583C(file);
    return 1;
}
}
