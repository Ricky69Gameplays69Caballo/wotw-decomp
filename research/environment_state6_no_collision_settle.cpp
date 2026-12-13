#include <stdint.h>

// State-6 no-collision path when the timer threshold does not raise the
// secondary transition flag. Collision resolution itself precedes this path.
extern "C" void Func80031FBCState6NoCollisionSettle(void *environment,
                                                      uint32_t object_index,
                                                      void *object) {
    uint8_t *bytes = static_cast<uint8_t *>(object);
    uint32_t subobject_address = *reinterpret_cast<uint32_t *>(bytes + 0x1B94);
    uint8_t *subobject = reinterpret_cast<uint8_t *>(
        static_cast<uintptr_t>(subobject_address));
    float timer = *reinterpret_cast<float *>(bytes + 0x1B64);
    const float timer_limit = *reinterpret_cast<volatile float *>(0x800F37F0u);
    const uint32_t interval = *reinterpret_cast<volatile uint32_t *>(0x800FC960u);
    uint8_t secondary_transition = 0;
    const float timer_magnitude = timer < 0.0f ? -timer : timer;
    if (timer_magnitude > timer_limit) {
        *reinterpret_cast<uint32_t *>(bytes + 0x1BA0) = 0;
    } else {
        uint32_t count = *reinterpret_cast<uint32_t *>(bytes + 0x1BA0) + 1;
        *reinterpret_cast<uint32_t *>(bytes + 0x1BA0) = count;
        if (count >= (interval >> 1))
            secondary_transition = 1;
    }
    if (secondary_transition != 0 && subobject[0x7B] == 8)
        return;
    float *velocity = reinterpret_cast<float *>(bytes + 0x1B60);
    if (secondary_transition != 0) {
        velocity[0] = 0.0f;
        velocity[1] = 0.0f;
        velocity[2] = 0.0f;
        bytes[0x1BAD] = 0;
        bytes[0x1BA4] = subobject[0x7B] == 9 ? 9 : 3;
    }
    float *position = reinterpret_cast<float *>(bytes + 0x1B6C);
    position[0] = position[0] + velocity[0];
    position[1] = position[1] + velocity[1];
    position[2] = position[2] + velocity[2];
    if (position[1] < *reinterpret_cast<volatile float *>(0x800F37F8u)) {
        using ChangeState = void (*)(void *, uint32_t, uint32_t, uint32_t);
        reinterpret_cast<ChangeState>(0x80030E64u)(environment, object_index, 12, 0);
    }
    if (subobject[0x7B] != 8) {
        float component = *reinterpret_cast<float *>(bytes + 0x1B7C);
        *reinterpret_cast<float *>(bytes + 0x1B7C) = component + 6.0f;
    }
}
