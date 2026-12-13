// Dolphin OS memory protection: __OSInitMemoryProtection (0x8008BAA4). With interrupts off it clears the memory
// interface's protection registers, masks the four MI channel interrupts and the address-error interrupt, routes
// all five to the MI interrupt handler (0x8008B920) and registers the reset hook (0x80185358). On a 24 MB console
// whose simulated memory is the full 24 MB it invalidates the upper mirror and switches the MI to that layout, then
// configures the BATs for the simulated size (0x8008B98C for up to 24 MB, 0x8008BA0C for up to 48 MB) and unmasks
// the address-error interrupt.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SIM_MEM_SIZE W(0x800000F0u)
#define PHYS_MEM_SIZE W(0x80000028u)
#define MI 0xCC004000u

extern "C" {
int func_8008B060(void);                                       // OSDisableInterrupts
int func_8008B088(int level);                                  // OSRestoreInterrupts
uint32_t func_8008B428(uint32_t mask);                         // __OSMaskInterrupts
uint32_t func_8008B4B0(uint32_t mask);                         // __OSUnmaskInterrupts
void *func_8008B0AC(int irq, void *handler);                   // __OSSetInterruptHandler
void func_8008BBBC(void *info);                                // OSRegisterResetFunction
void func_80089CF4(uint32_t addr, uint32_t len);               // DCInvalidateRange
void func_8008BA8C(void *bat_config);                          // run a BAT configuration routine untranslated
}

extern "C" void func_8008BAA4(void) {
    uint32_t sim = SIM_MEM_SIZE;
    int level = func_8008B060();
    H(MI + 0x20) = 0;
    H(MI + 0x10) = 0xFF;
    func_8008B428(0xF0000000u);
    for (int i = 0; i < 5; i++)
        func_8008B0AC(i, (void *)0x8008B920u);
    func_8008BBBC((void *)0x80185358u);
    if (SIM_MEM_SIZE < PHYS_MEM_SIZE && SIM_MEM_SIZE == 0x01800000u) {
        func_80089CF4(0x81800000u, 0x01800000u);
        H(MI + 0x28) = 2;
    }
    if (sim <= 0x01800000u)
        func_8008BA8C((void *)0x8008B98Cu);
    else if (sim <= 0x03000000u)
        func_8008BA8C((void *)0x8008BA0Cu);
    func_8008B4B0(0x08000000u);
    func_8008B088(level);
}
