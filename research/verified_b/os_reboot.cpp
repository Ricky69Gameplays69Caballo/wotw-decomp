// Dolphin OS OSReboot.c: __OSReboot (0x8008EBB8, named func_8008EBB8 in the inventory) - reload the boot DOL through the DVD and jump to it.
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;

int func_8008B060(void);                         // OSDisableInterrupts
void func_8008B074(void);                        // OSEnableInterrupts
void func_8008A560(void *);                      // OSClearContext
void func_8008A398(void *);                      // OSSetCurrentContext
void func_800932B0(void);                        // DVDInit-style helper
void func_80095560(int);
void func_80095570(void);
void func_80095A0C(void *callback);              // register the drive-state callback
uint32_t func_8008B428(uint32_t);                // __OSMaskInterrupts
uint32_t func_8008B4B0(uint32_t);                // __OSUnmaskInterrupts
OSTime func_8008E848(void);                      // OSGetTime
int func_80095914(void);                         // DVDGetDriveStatus-style check (0 = fault)
void func_8008BCB0(uint32_t);                    // fatal restart helper
uint8_t *func_8009590C(void);                    // current drive info
void func_8009AE2C(int);
void func_8009AE58(int);
void func_800951DC(void *block, int);            // DVDCancel-style
int func_80095468(void *block);                  // block state (non-zero: still busy)
void func_8009AB6C(int);
void func_80094E98(void *block, void *buf, uint32_t len, uint32_t offset, void *cb, int prio);   // DVDReadAbsAsyncPrio
void func_80089DD8(void *addr, uint32_t len);    // ICInvalidateRange
void func_80089E0C(void);
void func_8008EB9C(uint32_t entry);              // jump to the loaded image

#define R13(off) (*reinterpret_cast<uint32_t *>(0x802613A0u + (off)))
#define OS_TIMER_CLOCK (*(volatile uint32_t *)0x800000F8u / 4)

static void wait_while_busy(void *block) {          // poll a DVD block with a one second watchdog
    OSTime start = func_8008E848();
    uint32_t timer = OS_TIMER_CLOCK;
    while (func_80095468(block)) {
        if (func_80095914() == 0 || (OSTime)timer < func_8008E848() - start) func_8008BCB0(*(uint32_t *)0x817FFFFCu);
    }
}

void func_8008EBB8(uint32_t resetCode, uint32_t forceMenu) {
    uint8_t ctx[0x2C8];
    uint8_t block1[0x30], block2[0x30], block3[0x30];
    uint8_t *desc = (uint8_t *)0x801EE100u;
    uint32_t a, b, size, offset;
    OSTime start;
    uint32_t timer;
    (void)resetCode; (void)forceMenu;

    func_8008B060();
    a = R13(-0x7948);
    b = R13(-0x7944);
    *(uint32_t *)0x817FFFFCu = 0;
    *(uint32_t *)0x817FFFF8u = 0;
    *(uint8_t *)0x800030E2u = 1;
    *(uint32_t *)0x812FDFF0u = a;
    *(uint32_t *)0x812FDFECu = b;
    func_8008A560(ctx);
    func_8008A398(ctx);
    func_800932B0();
    func_80095560(1);
    func_80095570();
    R13(-0x7940) = 0;
    func_80095A0C((void *)0x8008EBACu);
    func_8008B428(0xFFFFFFE0u);
    func_8008B4B0(0x400);
    func_8008B074();
    start = func_8008E848();
    timer = OS_TIMER_CLOCK;
    while (R13(-0x7940) != 1) {
        if (func_80095914() == 0 || (OSTime)timer < func_8008E848() - start) func_8008BCB0(*(uint32_t *)0x817FFFFCu);
    }
    if (R13(-0x79F4) == 0) {
        if (func_8009590C()[8] != 0) {
            func_8009AE2C(0);
            func_8009AE58(0);
            func_800951DC(block1, 0);
            wait_while_busy(block1);
            func_8009AB6C(0);
        }
    }
    func_80094E98(block2, desc, 0x20, 0x2440, 0, 0);
    wait_while_busy(block2);
    size = (*(uint32_t *)(desc + 0x18) + 0x1F) & ~0x1Fu;
    offset = *(uint32_t *)(desc + 0x14) + 0x20 + 0x2440;
    func_80094E98(block3, (void *)0x81300000u, size, offset, 0, 0);
    wait_while_busy(block3);
    func_80089DD8((void *)0x81300000u, size);
    func_8008B060();
    func_80089E0C();
    func_8008EB9C(0x81300000u);
}
}
