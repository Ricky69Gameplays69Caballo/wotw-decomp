// UNVERIFIED draft. PlayStation-style `sce*` file API implemented on top of the Dolphin DVD library:
//   sceOpen (0x800C7444, 404 B), sceClose (0x800C75D8, 112 B), sceRead (0x800C7648, 88 B), sceLseek (0x800C76A0, 176 B).
#include "H_common.h"
extern "C" {

struct SceFile {                 // 0x44 bytes; 16 slots at 0x80203320
    int32_t  in_use;             // +0x00
    uint8_t  dvd_info[0x3C];     // +0x04 DVDFileInfo (copied from the stack after DVDFastOpen); +0x34 inside = file length (read at slot+0x38)
    int32_t  position;           // +0x40
};
static SceFile *slots() { return reinterpret_cast<SceFile *>(0x80203320u); }
typedef void (*Report)(const char *, ...);
static const Report report = reinterpret_cast<Report>(0x8008A9B4u);

// ---- sceOpen(path = r3, flags = r4, ...)   returns a slot index (fd) or -1.  Only read-only opens are accepted: flags bit 0 must be set
//      (the code computes flags ^ 1 and fails when the result is odd, i.e. when bit 0 was clear).
int32_t sceOpen(const char *path, uint32_t flags, ...) {
    if (((flags ^ 1u) & 1u) != 0) { report(reinterpret_cast<const char *>(0x80090000u - 0x62A8u), path); return -1; }      // "sceOpen: write access not supported"
    const int32_t entry = reinterpret_cast<int32_t (*)(const char *)>(0x80092A28u)(path);                               // DVDConvertPathToEntrynum
    if (entry == -1) { report(reinterpret_cast<const char *>(0x80090000u - 0x6264u), path); return -1; }                 // "file not found"
    uint8_t info[0x3C + 0x34];
    if (!reinterpret_cast<int32_t (*)(int32_t, void *)>(0x80092D1Cu)(entry, info + 0x00)) {                             // DVDFastOpen(entry, &info)
        report(reinterpret_cast<const char *>(0x80090000u - 0x6244u), path); return -1;                                 // "DVDOpen failed"
    }
    for (int32_t i = 0; i < 16; ++i) {
        SceFile &f = slots()[i];
        if (f.in_use != 0) continue;
        reinterpret_cast<void *(*)(void *, const void *, uint32_t)>(0x800827D0u)(f.dvd_info, info, 0x3C);               // memcpy (open-coded as 0x18-byte block copies)
        f.in_use = 1;
        f.position = 0;                                                                                                  // stwx r8(=0) at +0x40
        return i;
    }
    report(reinterpret_cast<const char *>(0x80090000u - 0x62E8u));                                                       // "too many open files"
    return -1;
}

// ---- sceClose(fd = r3): always returns 1
int32_t sceClose(int32_t fd) {
    SceFile &f = slots()[fd];
    if (f.in_use == 0) { report(reinterpret_cast<const char *>(0x80090000u - 0x6320u)); }                              // "close of an unopened file"
    else { reinterpret_cast<void (*)(void *)>(0x80092E58u)(f.dvd_info); f.position = 0; f.in_use = 0; }               // DVDClose
    return 1;
}

// ---- sceRead(fd = r3, buffer = r4, count = r5): forwards to the sector reader func_800C733C(file, count?, buffer?) and returns its result or -1
int32_t sceRead(int32_t fd, void *buffer, int32_t count) {
    SceFile *f = &slots()[fd];
    if (f == nullptr) { report(reinterpret_cast<const char *>(0x80090000u - 0x621Cu)); return -1; }
    return reinterpret_cast<int32_t (*)(SceFile *, void *, int32_t)>(0x800C733Cu)(f, count, buffer);                   // note: argument order (file, count, buffer) as in the register shuffle
}

// ---- sceLseek(fd = r3, offset = r4, whence = r5): 0 = SET, 1 = CUR, 2 = END (position = length - offset); returns the new position, -1 on bad fd
int32_t sceLseek(int32_t fd, int32_t offset, int32_t whence) {
    if (fd < 0) { report(reinterpret_cast<const char *>(0x80090000u - 0x61D8u)); return 0; }
    SceFile *f = &slots()[fd];
    if (f == nullptr) { report(reinterpret_cast<const char *>(0x80090000u - 0x61B4u)); return -1; }
    switch (whence) {
    case 0: f->position = offset; break;
    case 1: f->position = f->position + offset; break;
    case 2: f->position = *reinterpret_cast<int32_t *>(reinterpret_cast<uint8_t *>(f) + 0x38) - offset; break;     // file length is at slot+0x38
    default: break;
    }
    return f->position;
}
}
