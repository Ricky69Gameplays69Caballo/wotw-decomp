#include <stdint.h>

// State-5 timer-zero continuation for an empty player list. The two game
// services are kept as calls so their arguments remain visible at the ABI edge.
extern "C" void Func80031FBCState5BombZeroNoPlayers(void *environment,
                                                       uint32_t object_index,
                                                       void *object) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(0x801A5B44u)));
    const uint8_t object_id = *reinterpret_cast<uint8_t *>(
        static_cast<uint8_t *>(object) + 0x1BA5);
    const uint32_t sound_id = static_cast<uint32_t>(object_id) * 0xB400u + 0x520u;
    using PlayEffectSound = void (*)(uint32_t, float);
    PlayEffectSound play = reinterpret_cast<PlayEffectSound>(0x80043BD0u);
    play(static_cast<uint32_t>(reinterpret_cast<uintptr_t>(game)) + sound_id,
         *reinterpret_cast<volatile float *>(0x800F37D4u));
    using ChangeObjectState = void (*)(void *, uint32_t, uint32_t, uint32_t);
    ChangeObjectState change = reinterpret_cast<ChangeObjectState>(0x80030E64u);
    change(environment, object_index, 8, 0);
    // This segment is defined for an empty player list, which bypasses the scan.
}
