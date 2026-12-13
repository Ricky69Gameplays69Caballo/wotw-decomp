#include <stdint.h>

extern "C" void Func80031FBCState5BombZeroInitialEffect(void *object) {
    uint8_t *game = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(0x801A5B44u)));
    uint8_t *effect_manager = game + 0x2D888;
    uint32_t player_context = *reinterpret_cast<volatile uint32_t *>(game + 0x518);
    uint32_t special = 0;
    if (*reinterpret_cast<volatile uint8_t *>(static_cast<uintptr_t>(player_context) + 0x5BD) == 7) {
        uint32_t owner = *reinterpret_cast<uint32_t *>(static_cast<uint8_t *>(object) + 0x1B94);
        special = *reinterpret_cast<uint8_t *>(reinterpret_cast<uint8_t *>(static_cast<uintptr_t>(owner)) + 0x85) == 6;
    }
    using SpawnEffect = void (*)(uint32_t, uint32_t, void *, uint32_t, uint32_t,
                                 uint32_t, uint32_t, uint32_t, float);
    SpawnEffect spawn = reinterpret_cast<SpawnEffect>(0x8004DFCCu);
    float effect_scale = *reinterpret_cast<volatile float *>(0x800F37C0u);
    spawn(*reinterpret_cast<volatile uint32_t *>(effect_manager), 0x28,
          static_cast<uint8_t *>(object) + 0x1B6C, 0, 0, special, 0, 0, effect_scale);
}



