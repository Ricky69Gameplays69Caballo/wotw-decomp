#include <stdint.h>

// State 5 first asks the verified bomb classifier. This path segment covers
// only its false result, which falls through to the common auxiliary clear.
extern "C" void Func80031FBCState5NonBombPath(void *environment) {
    using IsBomb = int32_t (*)(void *, void *);
    IsBomb is_bomb = reinterpret_cast<IsBomb>(0x80031F18u);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 5)
            (void)is_bomb(environment, object);
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}
