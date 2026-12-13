// Dolphin OS OSRtc.c: __OSInitSram (0x8008C504), __OSLockSram (0x8008C640), __OSLockSramEx (0x8008C69C), UnlockSram (0x8008C6F8),
// OSGetSoundMode (0x8008CA8C), OSSetSoundMode (0x8008CB0C), OSGetWirelessID (0x8008CBB0), OSSetWirelessID (0x8008CC34),
// OSGetGbsMode (0x8008CCE0), OSSetGbsMode (0x8008CD50).
#include <stdint.h>
extern "C" {

struct SramControlBlock {
    uint8_t sram[64];
    uint32_t offset;       // +0x40
    int enabled;           // +0x44
    int locked;            // +0x48
    int sync;              // +0x4C
};
struct OSSram {            // layout used by the code (offsets from the start of the SRAM image)
    uint16_t checkSum;     // +0
    uint16_t checkSumInv;  // +2
    uint32_t ead0;         // +4
    uint32_t ead1;         // +8
    uint32_t counterBias;  // +0xC
    int8_t displayOffsetH; // +0x10
    uint8_t ntd;           // +0x11
    uint8_t language;      // +0x12
    uint8_t flags;         // +0x13
};

#define Scb (*reinterpret_cast<SramControlBlock *>(0x801ED6A0u))

int func_8008B060(void);                    // OSDisableInterrupts
void func_8008B088(int);                    // OSRestoreInterrupts
void func_80089CF4(void *, uint32_t);       // DCInvalidateRange
int func_80090314(int chan, int dev, void *cb);   // EXILock
int func_80090408(int chan);                // EXIUnlock
int func_8008FB54(int chan, int dev, int freq);   // EXISelect
int func_8008FC80(int chan);                // EXIDeselect
int func_8008EFEC(int chan, void *buf, int len, int type, void *cb);   // EXIImm
int func_8008F248(int chan, void *buf, int len, int type);             // EXIImmEx
int func_8008F2E8(int chan, void *buf, int len, int type, void *cb);   // EXIDma
int func_8008F3D4(int chan);                // EXISync
uint16_t func_8008CCE0(void);               // OSGetGbsMode
void func_8008CD50(uint16_t);               // OSSetGbsMode
int func_8008C6F8(int commit, uint32_t offset);   // UnlockSram

static inline void *lock_sram(uint32_t offset) {   // the code every accessor inlines
    int enabled = func_8008B060();
    if (Scb.locked) {
        func_8008B088(enabled);
        void *none = 0;
        __asm__("" : "+r"(none));          // callers dereference the result unchecked (as the original does): keep the null opaque
        return none;
    }
    Scb.enabled = enabled;
    Scb.locked = 1;
    return (uint8_t *)&Scb + offset;
}

void __OSInitSram(void) {
    int err;
    Scb.enabled = 0;
    Scb.locked = 0;
    func_80089CF4(&Scb, 0x40);
    if (!func_80090314(0, 1, 0)) {
        err = 0;
    } else if (!func_8008FB54(0, 1, 3)) {
        func_80090408(0);
        err = 0;
    } else {
        uint32_t cmd = 0x20000100;
        err = 0;
        err = !func_8008EFEC(0, &cmd, 4, 1, 0);
        err |= !func_8008F3D4(0);
        err |= !func_8008F2E8(0, &Scb, 0x40, 0, 0);
        err |= !func_8008F3D4(0);
        err |= !func_8008FC80(0);
        func_80090408(0);
        err = !err;
    }
    Scb.sync = err;
    Scb.offset = 0x40;
    func_8008CD50(func_8008CCE0());
}

void *__OSLockSram(void) { return lock_sram(0); }
void *__OSLockSramEx(void) { return lock_sram(0x14); }

int UnlockSram(int commit, uint32_t offset) {
    uint16_t *p;
    OSSram *sram;
    if (commit) {
        if (offset == 0) {
            sram = (OSSram *)&Scb;
            if ((sram->flags & 3) > 2) sram->flags &= ~3;
            sram->checkSum = sram->checkSumInv = 0;
            for (p = (uint16_t *)((uint8_t *)&Scb + 0xC); p < (uint16_t *)((uint8_t *)&Scb + 0x14); p++) {
                sram->checkSum += *p;
                sram->checkSumInv += ~*p;
            }
        }
        if (offset < Scb.offset) Scb.offset = offset;
        if (Scb.offset <= 0x14) {
            uint16_t gbs = *(uint16_t *)((uint8_t *)&Scb + 0x3C);
            if ((gbs & 0x7C00) == 0x5000 || (gbs & 0xC0) == 0xC0) *(uint16_t *)((uint8_t *)&Scb + 0x3C) = 0;
        }
        {
            uint32_t off = Scb.offset;
            uint32_t size = 0x40 - off;
            void *buf = (uint8_t *)&Scb + off;
            int ok;
            if (!func_80090314(0, 1, (void *)0x8008C38C)) {
                ok = 0;
            } else if (!func_8008FB54(0, 1, 3)) {
                func_80090408(0);
                ok = 0;
            } else {
                uint32_t cmd = (off << 6) + 0x100;
                cmd |= 0xA0000000u;
                int err = !func_8008EFEC(0, &cmd, 4, 1, 0);
                err |= !func_8008F3D4(0);
                err |= !func_8008F248(0, buf, size, 1);
                err |= !func_8008FC80(0);
                func_80090408(0);
                ok = !err;
            }
            Scb.sync = ok;
        }
        if (Scb.sync) Scb.offset = 0x40;
    }
    Scb.locked = 0;
    func_8008B088(Scb.enabled);
    return Scb.sync;
}

uint32_t OSGetSoundMode(void) {
    OSSram *sram = (OSSram *)lock_sram(0);
    uint32_t mode = (sram->flags & 4) ? 1 : 0;
    func_8008C6F8(0, 0);
    return mode;
}

void OSSetSoundMode(uint32_t mode) {
    OSSram *sram;
    mode <<= 6;
    mode &= 0x40;
    sram = (OSSram *)lock_sram(0);
    if (mode == (sram->ntd & 0x40)) {
        func_8008C6F8(0, 0);
        return;
    }
    sram->ntd &= ~0x40;
    sram->ntd |= mode;
    func_8008C6F8(1, 0);
}

uint16_t OSGetWirelessID(int channel) {
    uint8_t *ex = (uint8_t *)lock_sram(0x14);
    uint16_t id = *(uint16_t *)(ex + channel * 2 + 0x1C);
    func_8008C6F8(0, 0x14);
    return id;
}

void OSSetWirelessID(int channel, uint16_t id) {
    uint8_t *ex = (uint8_t *)lock_sram(0x14);
    uint16_t *slot = (uint16_t *)(ex + channel * 2 + 0x1C);
    if (*slot != id) {
        *slot = id;
        func_8008C6F8(1, 0x14);
    } else {
        func_8008C6F8(0, 0x14);
    }
}

uint16_t OSGetGbsMode(void) {
    uint8_t *ex = (uint8_t *)lock_sram(0x14);
    uint16_t mode = *(uint16_t *)(ex + 0x28);
    func_8008C6F8(0, 0x14);
    return mode;
}

void OSSetGbsMode(uint16_t mode) {
    uint8_t *ex;
    if ((mode & 0x7C00) == 0x5000 || (mode & 0xC0) == 0xC0) mode = 0;
    ex = (uint8_t *)lock_sram(0x14);
    if (mode == *(uint16_t *)(ex + 0x28)) {
        func_8008C6F8(0, 0x14);
    } else {
        *(uint16_t *)(ex + 0x28) = mode;
        func_8008C6F8(1, 0x14);
    }
}
}

