// Dolphin SDK fstload.c / dvd disk-ID helpers (0x80095EF0..0x80096254): DVDCompareDiskID (0x80095EF0: game name,
// company, disk number and version, 0xFF / empty fields match anything), the read-async callback forwarder
// (0x80095FE8), the boot FST loader state callback (0x80096018: disk ID -> BB2 -> FST, resets and re-reads on a
// cover error) and __fstLoad (0x800960F0: reads the disk ID and BB2 synchronously, publishes the FST location in low
// memory, copies the disk ID to 0x80000000, prints the disk information and moves the arena top below the FST).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define readCallback SDA(0x7888)
#define status SDA(0x7880)
#define bb2Ptr SDA(0x787C)
#define idTmp SDA(0x7878)
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define SB(a) (*(volatile int8_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_800C93EC(const void *a, const void *b, uint32_t n);   // strncmp
int func_80094F74(void *block, uint32_t addr, uint32_t len, uint32_t off, void (*cb)(int, void *));   // DVDReadAbsAsyncForBS
void func_80095424(void);                                      // DVDReset
int func_80095044(void *block, uint32_t id, void (*cb)(int, void *));   // DVDReadDiskID
int func_800954B4(void);                                       // DVDGetDriveStatus
uint32_t func_80089A2C(void);                                  // OSGetArenaHi
void func_80089A3C(uint32_t hi);                               // OSSetArenaHi
void func_800827D0(void *dst, uint32_t src, uint32_t n);       // memcpy
void func_8008A9B4(uint32_t fmt, ...);                         // OSReport

int func_80095EF0(const int8_t *id1, const int8_t *id2) {
    if (id1[0] != 0 && id2[0] != 0 && func_800C93EC(id1, id2, 4) != 0)
        return 0;
    if (id1[4] == 0 || id2[4] == 0 || func_800C93EC(id1 + 4, id2 + 4, 2) != 0)
        return 0;
    uint8_t a = (uint8_t)id1[6], b = (uint8_t)id2[6];
    if (a != 0xFF && b != 0xFF && a != b)
        return 0;
    a = (uint8_t)id1[7];
    b = (uint8_t)id2[7];
    if (a != 0xFF && b != 0xFF && a != b)
        return 0;
    return 1;
}

void func_80095FE8(int result, void *block) {
    void (*cb)(int, void *) = (void (*)(int, void *))readCallback;
    if (cb)
        cb(result, block);
}

void func_80096018(int result, void *block) {
    if (result > 0) {
        uint32_t s = status;
        if (s == 0) {
            status = 1;
            func_80094F74(block, bb2Ptr, 0x20, 0x420, func_80096018);
        } else if (s == 1) {
            status = 2;
            uint32_t bb2 = bb2Ptr;
            func_80094F74(block, W(bb2 + 0x10), (W(bb2 + 8) + 0x1F) & ~0x1Fu, W(bb2 + 4), func_80096018);
        }
    } else if (result == -1) {
    } else if (result == -4) {
        status = 0;
        func_80095424();
        func_80095044(block, idTmp, func_80096018);
    }
}

void func_800960F0(void) {
    uint8_t buf[0x3F];
    func_80089A2C();
    idTmp = ((uint32_t)buf + 0x1F) & ~0x1Fu;
    bb2Ptr = (0x801EF498u + 0x1F) & ~0x1Fu;
    func_80095424();
    func_80095044((void *)0x801EF4D8u, idTmp, func_80096018);
    while (func_800954B4() != 0)
        ;
    W(0x80000038u) = W(bb2Ptr + 0x10);
    W(0x8000003Cu) = W(bb2Ptr + 0xC);
    func_800827D0((void *)0x80000000u, idTmp, 0x20);
    func_8008A9B4(0x802595C8u);
    func_8008A9B4(0x80186A00u, SB(0x80000000u), SB(0x80000001u), SB(0x80000002u), SB(0x80000003u));
    func_8008A9B4(0x80186A1Cu, SB(0x80000004u), SB(0x80000005u));
    func_8008A9B4(0x80186A34u, B(0x80000006u));
    func_8008A9B4(0x80186A48u, B(0x80000007u));
    func_8008A9B4(0x80186A5Cu, B(0x80000008u) == 0 ? 0x802595CCu : 0x802595D0u);
    func_8008A9B4(0x802595C8u);
    func_80089A3C(W(bb2Ptr + 0x10));
}
}
