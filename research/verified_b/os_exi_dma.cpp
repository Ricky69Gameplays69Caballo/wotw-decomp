// Dolphin EXI bios. SetExiInterruptMask (0x8008EEF8) masks or unmasks a channel's EXI interrupt by whether anyone
// listens (the channel's EXI callback; channel 0 also serves channel 2's device, channel 2 the debugger interrupt
// handler) unless the channel is locked out (state bit 0x10). EXIDma (0x8008F2E8) starts a DMA on a selected, idle
// channel: installs the transfer-complete callback (clearing and unmasking its interrupt), marks the channel busy
// and programs the channel's DMA address, length and control registers.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define ECB 0x801EE120u                                         // EXIControl[3], 0x40 each
#define STATE_DMA 1
#define STATE_IMM 2
#define STATE_SELECTED 4
#define STATE_LOCKED 0x10

extern "C" {
int func_8008B060(void);                                        // OSDisableInterrupts
int func_8008B088(int level);                                   // OSRestoreInterrupts
uint32_t func_8008B428(uint32_t mask);                          // __OSMaskInterrupts
uint32_t func_8008B4B0(uint32_t mask);                          // __OSUnmaskInterrupts
void *func_8008B0C8(int irq);                                   // __OSGetInterruptHandler
int func_8008F620(int chan, int exi, int tc, int ext);          // EXIClearInterrupts
}

extern "C" void func_8008EEF8(int chan, uint8_t *exi) {
    uint8_t *exi2 = (uint8_t *)(ECB + 0x80);
    switch (chan) {
    case 0:
        if ((W(exi) == 0 && W(exi2) == 0) || (W(exi + 0xC) & STATE_LOCKED))
            func_8008B428(0x410000);
        else
            func_8008B4B0(0x410000);
        break;
    case 1:
        if (W(exi) == 0 || (W(exi + 0xC) & STATE_LOCKED))
            func_8008B428(0x80000);
        else
            func_8008B4B0(0x80000);
        break;
    case 2:
        if (func_8008B0C8(0x19) == 0 || (W(exi + 0xC) & STATE_LOCKED))
            func_8008B428(0x40);
        else
            func_8008B4B0(0x40);
        break;
    }
}

extern "C" int func_8008F2E8(int chan, uint32_t buf, uint32_t len, uint32_t type, void *callback) {
    uint8_t *exi = (uint8_t *)(ECB + chan * 0x40);
    int enabled = func_8008B060();
    if ((W(exi + 0xC) & (STATE_DMA | STATE_IMM)) || !(W(exi + 0xC) & STATE_SELECTED)) {
        func_8008B088(enabled);
        return 0;
    }
    W(exi + 4) = (uint32_t)callback;
    if (W(exi + 4) != 0) {
        func_8008F620(chan, 0, 1, 0);
        func_8008B4B0(0x200000u >> (chan * 3));
    }
    W(exi + 0xC) |= STATE_DMA;
    uint32_t reg = 0xCC006800u + chan * 0x14;
    W(reg + 4) = buf & 0x03FFFFE0u;
    W(reg + 8) = len;
    W(reg + 0xC) = (type << 2) | 3;
    func_8008B088(enabled);
    return 1;
}
