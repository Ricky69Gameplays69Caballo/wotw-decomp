// Dolphin dsp.c: DSPInit (0x800D09CC). Prints the debug banner, and on the first call registers the library version,
// installs __DSPHandler (0x800D0C60) for the DSP interrupt, unmasks it, acknowledges / masks the DSP interrupt bits in the
// DSP control register and resets the task list.
#include <stdint.h>
extern "C" {

void func_800D0C10(const char *fmt, ...);               // __DSP_debug_printf
void func_80088F94(const char *id);                     // OSRegisterVersion
int func_8008B060(void);                                // OSDisableInterrupts
void func_8008B088(int level);                          // OSRestoreInterrupts
void func_8008B0AC(int irq, void *handler);             // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);                      // __OSUnmaskInterrupts

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define DSPCR (*(volatile uint16_t *)0xCC00500Au)

void func_800D09CC(void) {
    int level;

    func_800D0C10((const char *)0x80190330u, (const char *)0x80190350u, (const char *)0x8019035Cu);
    if (SDA(0x74E8) == 1) return;
    func_80088F94(*(const char **)(0x802613A0u - 0x7B00));
    level = func_8008B060();
    func_8008B0AC(7, (void *)0x800D0C60u);
    func_8008B4B0(0x01000000);
    DSPCR = (DSPCR & ~0xA8) | 0x800;
    DSPCR = DSPCR & ~0xAC;
    SDA(0x74CC) = 0;
    SDA(0x74C0) = 0;
    SDA(0x74C8) = 0;
    SDA(0x74C4) = 0;
    SDA(0x74E8) = 1;
    func_8008B088(level);
}
}
