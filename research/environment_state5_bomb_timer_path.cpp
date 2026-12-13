#include <stdint.h>

// State-5 bomb objects with a nonzero timer dispatch the timer-derived audio
// event, decrement the timer, and rejoin the common object-loop tail.
extern "C" void Func80031FBCState5BombTimerPath(void *environment) {
    using IsBomb = int32_t (*)(void *, void *);
    using DispatchTimerSound = void (*)(uint32_t, uint32_t, uint32_t);
    IsBomb is_bomb = reinterpret_cast<IsBomb>(0x80031F18u);
    DispatchTimerSound dispatch_sound = reinterpret_cast<DispatchTimerSound>(0x80060324u);
    volatile uint8_t *game = reinterpret_cast<volatile uint8_t *>(
        static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(0x801A5B44u)));
    const uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
    uint8_t *object = static_cast<uint8_t *>(environment) + 0x22AC;
    for (uint32_t index = 0; index < 50; ++index, object += 0x1BB0) {
        if (object[0x1BA4] == 5 && is_bomb(environment, object) != 0) {
            uint32_t timer = *reinterpret_cast<uint32_t *>(object + 0x1BA0);
            if (timer != 0) {
                const uint32_t channel = *reinterpret_cast<volatile uint32_t *>(game + 0x2D88C);
                const uint8_t tick = object[0x1BA5];
                const uint8_t elapsed_units = static_cast<uint8_t>(timer / interval);
                dispatch_sound(channel, tick, elapsed_units);
                *reinterpret_cast<uint32_t *>(object + 0x1BA0) = timer - 1;
            }
        }
        *reinterpret_cast<uint32_t *>(object + 0x1120) = 0;
    }
}
