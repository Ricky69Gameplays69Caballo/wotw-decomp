#include <stdint.h>

// State 4 counts frames to the arena interval, then advances to state 3.
// This candidate covers that state branch in the original 50-entry loop.
extern "C" void Func80031FBCState4IntervalTransitionPath(void *environment) {
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    const uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960);
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 4) {
            const uint32_t timer = *reinterpret_cast<uint32_t *>(object + 0x1BA0) + 1;
            *reinterpret_cast<uint32_t *>(object + 0x1BA0) = timer;
            if (timer > interval)
                object[0x1BA4] = 3;
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}
