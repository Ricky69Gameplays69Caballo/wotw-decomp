// Dolphin EXI bios: EXILock (0x80090314). Takes the channel lock for a device, or, while another holder has it,
// queues the device's unlock callback (once per device) and fails.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define ECB 0x801EE120u                                         // EXIControl[3], 0x40 each: items +0x24, queue +0x28
#define STATE_LOCKED 0x10

extern "C" {
int func_8008B060(void);                                        // OSDisableInterrupts
int func_8008B088(int level);                                   // OSRestoreInterrupts
void func_8008EEF8(int chan, uint8_t *exi);                     // SetExiInterruptMask
}

extern "C" int func_80090314(int chan, uint32_t dev, void *unlocked) {
    uint8_t *exi = (uint8_t *)(ECB + chan * 0x40);
    int enabled = func_8008B060();
    if (W(exi + 0xC) & STATE_LOCKED) {
        if (unlocked != 0) {
            int n = (int)W(exi + 0x24);
            for (int i = 0; i < n; i++) {
                if (W(exi + 0x28 + i * 8) == dev) {
                    func_8008B088(enabled);
                    return 0;
                }
            }
            W(exi + 0x2C + n * 8) = (uint32_t)unlocked;
            W(exi + 0x28 + W(exi + 0x24) * 8) = dev;
            W(exi + 0x24) = W(exi + 0x24) + 1;
        }
        func_8008B088(enabled);
        return 0;
    }
    W(exi + 0xC) |= STATE_LOCKED;
    W(exi + 0x18) = dev;
    func_8008EEF8(chan, exi);
    func_8008B088(enabled);
    return 1;
}
