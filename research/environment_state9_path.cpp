#include <stdint.h>

// State 9 counts down its local byte counter and deactivates the selected
// environment object when the incremented value is exactly twenty.
extern "C" void Func80031FBCState9DeactivatePath(void *environment) {
    using DeactivateObject = void (*)(void *, uint32_t);
    DeactivateObject deactivate = reinterpret_cast<DeactivateObject>(0x80030E00u);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 9) {
            const uint8_t counter = static_cast<uint8_t>(object[0x1BAD] + 1);
            object[0x1BAD] = counter;
            if (counter == 0x14)
                deactivate(environment, index);
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}
